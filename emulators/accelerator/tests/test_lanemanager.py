import asyncio, pytest
from accelerator import cper, mctp, pldm
from accelerator.device import Accelerator, Lane
from accelerator.lanemanager import LaneManager

class Pipe:
    def __init__(self): self.r = asyncio.StreamReader()
    def write(self, d): self.r.feed_data(d)

async def fake_bmc(to_bmc, to_dev, store):
    """Answers every CPER event; stores the record ids it received."""
    dec = mctp.FrameDecoder(); re = mctp.Reassembler()
    while True:
        data = await to_bmc.r.read(256)
        if not data: return
        for raw in dec.feed(data):
            got = re.add(mctp.Packet.decode(raw))
            if got:
                src, tag, to, msg = got
                ev = pldm.decode_platform_event_request(msg[1:])
                store.append(int.from_bytes(ev["cper"][96:104], "little"))
                resp = pldm.Header(False, ev["header"].instance, 2, 0x0A).encode() + bytes([0, 0])
                for p in mctp.fragment(src, 8, tag, False, pldm.mctp_msg(resp)):
                    to_dev.write(mctp.encode_frame(p.encode()))

def setup_lanes(names):
    taps, store = [], {}
    acc = Accelerator(9, 8, taps.append); tasks = []
    for n in names:
        to_bmc, to_dev = Pipe(), Pipe()
        acc.add_lane(Lane(n, to_dev.r, to_bmc, taps.append)); store[n] = []
        tasks.append(asyncio.create_task(fake_bmc(to_bmc, to_dev, store[n])))
    return acc, store, tasks, taps

async def test_failover_zero_lost_and_switch_time():
    acc, store, tasks, taps = setup_lanes(["serial-a", "serial-b"])
    events = []
    lm = LaneManager(acc, ["serial-a", "serial-b"], retries=1, ack_timeout_s=0.15, notify=lambda k, i: events.append((k, i)))
    ids = list(range(20)); results = []
    for i in ids:
        if i == 10: acc.lanes["serial-a"].cut = True                  # cable cut mid-stream
        results.append(await lm.send(cper.build_record("hbm_uncorrectable", seq=i)))
    received = set(store["serial-a"]) | set(store["serial-b"])
    assert received == set(ids) and lm.lost == 0 and all(r.ok for r in results)       # zero lost
    assert [k for k, _ in events if k == "switch"] == ["switch"] and lm.active == "serial-b"
    sw = [r for r in results if r.switched][0]
    assert sw.attempts == 3 and 290 <= sw.switch_ms < 1500             # 2 timeouts of 0.15 s measured from the first unanswered send + resend
    assert all(i in store["serial-a"] for i in range(10)) and all(i in store["serial-b"] for i in range(10, 20))
    acc.close(); [t.cancel() for t in tasks]

async def test_all_lanes_down_counts_loss_honestly():
    acc, store, tasks, taps = setup_lanes(["serial-a", "serial-b"])
    for l in acc.lanes.values(): l.cut = True
    lm = LaneManager(acc, ["serial-a", "serial-b"], retries=0, ack_timeout_s=0.1)
    r = await lm.send(cper.build_record("pcie_aer", seq=1))
    assert r.ok is False and lm.lost == 1 and lm.failed == set()      # loss counted; state reset so the next report tries every lane again
    acc.close(); [t.cancel() for t in tasks]

async def test_lost_ack_gives_duplicate_not_loss():
    """BMC receives the report but the answer path is cut: the report is resent on the other lane (a counted duplicate)."""
    acc, store, tasks, taps = setup_lanes(["serial-a", "serial-b"])
    # break only the device's receive side on lane A: BMC gets data, ack is dropped
    acc.lanes["serial-a"].reader = asyncio.StreamReader()
    lm = LaneManager(acc, ["serial-a", "serial-b"], retries=0, ack_timeout_s=0.15)
    r = await lm.send(cper.build_record("cache_corrected", seq=5))
    assert r.ok and r.switched and store["serial-a"] == [5] and store["serial-b"] == [5]    # delivered twice, none lost
    acc.close(); [t.cancel() for t in tasks]


async def test_single_lane_recovers_after_all_down():
    """With only one lane, a failure must not poison later reports: after the cable is restored the next report is delivered."""
    acc, store, tasks, taps = setup_lanes(["serial-a"])
    lm = LaneManager(acc, ["serial-a"], retries=0, ack_timeout_s=0.1)
    acc.lanes["serial-a"].cut = True
    r1 = await lm.send(cper.build_record("pcie_aer", seq=1)); assert not r1.ok and lm.lost == 1
    acc.lanes["serial-a"].cut = False
    r2 = await lm.send(cper.build_record("pcie_aer", seq=2)); assert r2.ok and store["serial-a"] == [2]
    acc.close(); [t.cancel() for t in tasks]


def test_a_lane_rate_makes_the_bmc_bytes_arrive_slowly():
    """P07a timing: 4 KB at 16 KB/s must take about a quarter of a second to read; without a rate it is instant."""
    import asyncio, time
    from accelerator import device, mctp
    async def run(rate):
        r = asyncio.StreamReader()
        frame = mctp.encode_frame(mctp.Packet(8, 9, True, True, 0, True, 0, b"\x01" * 60).encode())
        for _ in range(60): r.feed_data(frame)
        r.feed_eof()
        lane = device.Lane("t", r, type("W", (), {"write": lambda *a: None, "close": lambda *a: None})(), lambda ev: None)
        lane.rate_bps = rate
        t0 = time.monotonic(); n = 0
        async for _ in lane.read_packets(): n += 1
        return time.monotonic() - t0, n
    fast, n1 = asyncio.run(run(0)); slow, n2 = asyncio.run(run(16000))
    assert n1 == n2 == 60 and fast < 0.1 and slow >= 0.2
