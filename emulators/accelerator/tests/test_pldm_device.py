import asyncio, struct, pytest
from accelerator import mctp, pldm
from accelerator.device import Accelerator, Lane

def test_cper_event_layout_matches_libpldm_struct():
    cper = b"CPER" + bytes(10)
    req = pldm.platform_event_request(5, 0x20, cper)
    # header(3) + fv(1) tid(1) class(1) + [cper fv(1) type(1) len(2 LE)] + data
    assert req[:3] == bytes([0x85, 0x02, 0x0A]) and req[3:6] == bytes([0x01, 0x20, 0x07])
    assert struct.unpack_from("<BBH", req, 6) == (1, 0, len(cper)) and req[10:] == cper
    d = pldm.decode_platform_event_request(req)
    assert d["event_class"] == 7 and d["cper"] == cper and d["cper_format_type"] == 0

def test_terminus_discovery_and_unknown():
    t = pldm.Terminus(0x20)
    assert t.handle(pldm.request(1, 0, 0x02)) == bytes([0x01, 0x00, 0x02, 0x00, 0x20])        # GetTID
    types = t.handle(pldm.request(2, 0, 0x04))
    assert types[3] == 0 and types[4] == 0b101 and len(types) == 4 + 8
    unk = t.handle(pldm.request(3, 5, 0x77))
    assert unk[3] == pldm.CC_UNSUPPORTED_CMD and (5, 0x77) in t.seen
    assert t.handle(bytes([0x01, 0x00, 0x02, 0x00, 0x20])) is None                             # a response is ignored

async def test_end_to_end_over_loopback_serial():
    """A fake BMC reads frames from the lane, decodes the CPER, and answers; the accelerator sees success."""
    taps = []
    a_r, b_w = asyncio.StreamReader(), None
    # in-memory duplex: two pipes
    class Pipe:
        def __init__(self): self.r = asyncio.StreamReader()
        def write(self, d): self.r.feed_data(d)
        async def drain(self): pass
    to_bmc, to_dev = Pipe(), Pipe()
    lane = Lane("serial-a", to_dev.r, to_bmc, taps.append)
    acc = Accelerator(9, 8, taps.append); acc.add_lane(lane)
    async def bmc():
        dec = mctp.FrameDecoder(); re = mctp.Reassembler(); got = None
        while got is None:
            for raw in dec.feed(await to_bmc.r.read(256)):
                got = re.add(mctp.Packet.decode(raw)) or got
        src, tag, to, msg = got
        ev = pldm.decode_platform_event_request(msg[1:])
        resp = pldm.Header(False, ev["header"].instance, 2, 0x0A).encode() + bytes([0, 0])
        for p in mctp.fragment(src, 8, tag, False, pldm.mctp_msg(resp)):
            to_dev.write(mctp.encode_frame(p.encode()))
        return ev
    cper = bytes(range(150))
    res, ev = await asyncio.gather(acc.send_cper("serial-a", cper), bmc())
    assert res["ok"] and ev["cper"] == cper
    assert any(t["dir"] == "tx" and t["lane"] == "serial-a" for t in taps)
    acc.close()

async def test_cut_lane_times_out_and_records_loss():
    taps = []
    class Pipe:
        def __init__(self): self.r = asyncio.StreamReader()
        def write(self, d): self.r.feed_data(d)
    lane = Lane("serial-a", asyncio.StreamReader(), Pipe(), taps.append); lane.cut = True
    acc = Accelerator(9, 8, taps.append); acc.add_lane(lane)
    res = await acc.send_cper("serial-a", b"x" * 20, timeout=0.2)
    assert res == {**res, "ok": False, "reason": "timeout"} and taps[0]["cut"] is True
    acc.close()


def test_getpdr_returns_one_valid_terminus_locator_pdr():
    t = pldm.Terminus(0x20, eid=9)
    info = t.handle(pldm.request(8, 2, 0x50))
    n, size, largest = struct.unpack_from("<III", info, 3 + 1 + 1 + 26)
    assert (n, size, largest) == (1, 19, 19)
    r = t.handle(pldm.request(9, 2, 0x51, bytes(13)))
    cc, nxt, xfer, flag, count = struct.unpack_from("<BIIBH", r, 3)
    rec = r[3 + 12:3 + 12 + count]
    assert cc == 0 and nxt == 0 and flag == 0x05 and count == 19 and len(rec) == 19
    assert r[-1] == pldm.crc8(rec)
    handle, ver, ptype, change, dlen = struct.unpack_from("<IBBHH", rec)
    assert (ver, ptype, dlen) == (1, 1, 9) and rec[-1] == 9 and rec[10 + 3] == 0x20      # locator value = EID 9, TID 0x20

def test_pdr_modes():
    assert pldm.Terminus(pdr_mode="error").handle(pldm.request(1, 2, 0x51, bytes(13)))[3] == 0x82
    e = pldm.Terminus(pdr_mode="empty").handle(pldm.request(1, 2, 0x51, bytes(13)))
    assert struct.unpack_from("<H", e, 3 + 1 + 4 + 4 + 1)[0] == 0                              # zero-length record, the crash-reproducer


async def _loop_lane(kind):
    """Lane over in-memory pipes; returns (lane, bmc_side_reader, feed_to_lane)."""
    class Pipe:
        def __init__(self): self.r = asyncio.StreamReader()
        def write(self, d): self.r.feed_data(d)
    to_bmc, to_dev = Pipe(), Pipe(); taps = []
    return Lane("x", to_dev.r, to_bmc, taps.append, kind=kind), to_bmc, to_dev, taps

async def test_i2c_lane_sends_whole_message_record_and_reads_records():
    lane, to_bmc, to_dev, taps = await _loop_lane("i2c")
    msg = bytes([0x01]) + bytes(range(150))
    lane.send_message(8, 9, True, 3, msg)
    rec = await to_bmc.r.read(500)
    assert rec[0] == 0xA5 and int.from_bytes(rec[1:3], "big") == 3 + len(msg) and rec[3:6] == bytes([8, 9, 0x0B]) and rec[6:] == msg
    to_dev.write(bytes([0xA5]) + (3 + 4).to_bytes(2, "big") + bytes([8, 9, 0x03]) + b"\x01abc")     # BMC -> device (tag 3, owner clear)
    it = lane.read_packets(); p = await asyncio.wait_for(it.__anext__(), 2)
    assert (p.src, p.dest, p.tag, p.to, p.som, p.eom, p.payload) == (8, 9, 3, False, True, True, b"\x01abc")

async def test_usb_lane_wraps_packets_in_dsp0283_transfers_and_splits_multi_packet_transfers():
    lane, to_bmc, to_dev, taps = await _loop_lane("usb")
    pkts = mctp.fragment(8, 9, 2, True, bytes(100))
    for p in pkts: lane.send_packet(p)
    raw = await to_bmc.r.read(500); first = pkts[0].encode()
    assert int.from_bytes(raw[:2], "big") == len(first) + 4 and raw[2:6] == bytes([0x1A, 0xB4, 0x00, len(first) + 4]) and raw[6:6 + len(first)] == first
    a, b = mctp.Packet(9, 8, True, False, 0, False, 1, b"AAAA"), mctp.Packet(9, 8, False, True, 1, False, 1, b"BB")
    xfer = b"".join(bytes([0x1A, 0xB4, 0, len(q.encode()) + 4]) + q.encode() for q in (a, b))     # two packets in ONE transfer
    to_dev.write(len(xfer).to_bytes(2, "big") + xfer)
    it = lane.read_packets()
    got = [await asyncio.wait_for(it.__anext__(), 2) for _ in range(2)]
    assert [g.payload for g in got] == [b"AAAA", b"BB"] and got[0].som and got[1].eom


async def test_a_device_that_lost_its_endpoint_id_answers_only_control_messages_until_given_one():
    """P09 (E41b): after reset_endpoint the device ignores PLDM and answers Get Endpoint ID with 0; a Set Endpoint ID puts it back in service."""
    class Pipe:
        def __init__(self): self.r = asyncio.StreamReader()
        def write(self, d): self.r.feed_data(d)
        async def drain(self): pass
    to_bmc, to_dev = Pipe(), Pipe()
    lane = Lane("serial-a", to_dev.r, to_bmc, lambda e: None)
    acc = Accelerator(9, 8, lambda e: None); acc.add_lane(lane)

    def send(msg):
        for p in mctp.fragment(9, 8, 1, True, msg): to_dev.write(mctp.encode_frame(p.encode()))

    async def reply(timeout=0.4):
        dec = mctp.FrameDecoder(); re = mctp.Reassembler()
        try:
            while True:
                for raw in dec.feed(await asyncio.wait_for(to_bmc.r.read(256), timeout)):
                    got = re.add(mctp.Packet.decode(raw))
                    if got: return got[3]
        except asyncio.TimeoutError:
            return None

    ctl_get_eid = bytes([mctp.MSG_CONTROL, 0x80 | 1, mctp.CTRL_GET_EID])
    ctl_set_eid = bytes([mctp.MSG_CONTROL, 0x80 | 2, mctp.CTRL_SET_EID, 0x00, 9])
    send(ctl_set_eid); r = await reply(); assert r is not None and r[-2] == 9
    acc.reset_endpoint()
    send(pldm.mctp_msg(pldm.request(1, 0, 0x02)))                 # PLDM GetTID: ignored while unconfigured
    assert await reply() is None
    send(ctl_get_eid); r = await reply(); assert r is not None and r[4] == 0, "Get Endpoint ID reports 0"
    send(pldm.mctp_msg(pldm.request(2, 0, 0x02)))
    assert await reply() is None
    send(ctl_set_eid); assert await reply() is not None
    send(pldm.mctp_msg(pldm.request(3, 0, 0x02))); r = await reply(); assert r is not None, "back in service after Set Endpoint ID"
    acc.close()
