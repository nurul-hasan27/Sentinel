"""The firmware device inside the Accelerator: MCTP framing, request/response routing, dark time after activation."""
import asyncio, struct, time, pytest
from accelerator import banks, fd, mctp, pldm
from accelerator.device import Accelerator, Lane
from ua_model import hdr, s

pytestmark = pytest.mark.skipif(not fd.available(), reason="run bench/build-fd-lib.sh first")


class Pipe:
    def __init__(self): self.r = asyncio.StreamReader()
    def write(self, d): self.r.feed_data(d)
    async def drain(self): pass


class FakeBmc:
    """Plays the BMC end of one serial lane: sends PLDM requests, answers the device's own requests."""
    def __init__(self, image):
        self.to_bmc, self.to_dev, self.image = Pipe(), Pipe(), image
        self.dec, self.re, self.inst, self.q, self.done = mctp.FrameDecoder(), mctp.Reassembler(), 0, asyncio.Queue(), {}
        self.reader = asyncio.create_task(self._read())

    async def _read(self):
        while True:
            for raw in self.dec.feed(await self.to_bmc.r.read(512)):
                m = self.re.add(mctp.Packet.decode(raw))
                if not m: continue
                src, tag, to, msg = m
                if msg[1] & 0x80: await self._answer(src, tag, msg[1:])          # the device asks (data, completion notices)
                else: self.q.put_nowait(m)

    def send(self, pldm_msg, to=True, tag=1):
        for p in mctp.fragment(9, 8, tag, to, pldm.mctp_msg(pldm_msg)):
            self.to_dev.write(mctp.encode_frame(p.encode()))

    async def call(self, cmd, payload=b"", timeout=2.0):
        self.inst = (self.inst + 1) & 0x1F
        self.send(hdr(True, self.inst, cmd) + payload, tag=self.inst & 7)
        while True:
            src, tag, to, msg = await asyncio.wait_for(self.q.get(), timeout)
            return msg[1:]

    async def _answer(self, src, tag, body):
        cmd, inst, pl = body[2], body[0] & 0x1F, body[3:]
        if cmd == 0x15:
            off, ln = struct.unpack("<II", pl[:8]); resp = hdr(False, inst, cmd) + b"\0" + self.image[off:off + ln].ljust(ln, b"\0")
        else:
            self.done[cmd] = pl[0]; resp = hdr(False, inst, cmd) + b"\0"
        self.send(resp, to=False, tag=tag)


async def test_update_over_lane_then_dark_time_then_new_version(tmp_path):
    img = banks.build_image("1.1.0", 0x11)
    bmc = FakeBmc(img)
    acc = Accelerator(9, 8, lambda t: None); acc.add_lane(Lane("serial-a", bmc.to_dev.r, bmc.to_bmc, lambda t: None))
    acc.enable_firmware(tmp_path / "dev", dark_s=0.6, activation_s=1)
    r = acc.terminus.handle(pldm.request(1, 0, 0x04)); assert r[4] & (1 << 5)              # type 5 advertised
    r = acc.terminus.handle(pldm.request(2, 0, 0x05, bytes([5]))); assert r[4] & (1 << 2) and r[4 + 2] & 1 == 1   # commands 0x02 and 0x10
    assert (await bmc.call(0x10, struct.pack("<IHBH", 64, 1, 1, 0) + s("1.1.0")))[3] == 0
    assert (await bmc.call(0x13, bytes([5]) + struct.pack("<HHBI", 0x0A, 1, 0, 10100) + s("1.1.0")))[3:6] == bytes([0, 0, 0])
    r = await bmc.call(0x14, struct.pack("<HHBIII", 0x0A, 1, 0, 10100, len(img), 0) + s("1.1.0")); assert r[3:5] == bytes([0, 0])
    for _ in range(300):
        if 0x18 in bmc.done: break
        await asyncio.sleep(0.05)
    assert bmc.done == {0x16: 0, 0x17: 0, 0x18: 0} and acc.banks.version == "1.0.0"
    r = await bmc.call(0x1A, bytes([1])); assert r[3] == 0                                   # self-contained activation
    t0 = time.monotonic()
    await asyncio.sleep(0.5)                                                                 # inside the dark period (starts 0.3 s later)
    assert acc.banks.version == "1.1.0" and time.monotonic() < acc.dark_until
    await asyncio.sleep(1.0)
    kinds = [e["kind"] for e in acc.fw_events]
    assert "reboot" in kinds and kinds[-1] == "ready" and acc.fw_events[-1]["version"] == "1.1.0"
    acc.close()


async def test_hung_firmware_never_confirms_its_start_and_the_next_start_is_recovery_mode(tmp_path):
    bmc = FakeBmc(b"")
    acc = Accelerator(9, 8, lambda t: None); acc.add_lane(Lane("serial-a", bmc.to_dev.r, bmc.to_bmc, lambda t: None))
    acc.enable_firmware(tmp_path / "dev", dark_s=0.05)
    acc.hang_after_s, acc.confirm_after_s = 0.2, 0.5
    acc.banks.state["active"] = "A"
    # make the running image a hanging one: build it into bank A in place
    acc.banks._put("A", banks.build_image("1.1.0", hangs=True)); acc.banks._save()
    await acc.reboot(dark_s=0.05, activate_pending=False)
    await asyncio.sleep(0.8)                                          # hang at 0.2 s, the confirm moment (0.5 s) passes while hung
    kinds = [e["kind"] for e in acc.fw_events]
    assert "firmware-hang" in kinds and acc.banks.state["unclean"] is True
    await acc.reboot(dark_s=0.05, activate_pending=False)             # the BMC resets the hung device
    assert acc.recovery is True and any(e["kind"] == "recovery" for e in acc.fw_events)
    await asyncio.sleep(0.3)
    assert time.monotonic() >= acc.dark_until                         # recovery mode answers (it did not hang again)
    acc.close()


async def test_healthy_firmware_confirms_its_start(tmp_path):
    bmc = FakeBmc(b"")
    acc = Accelerator(9, 8, lambda t: None); acc.add_lane(Lane("serial-a", bmc.to_dev.r, bmc.to_bmc, lambda t: None))
    acc.enable_firmware(tmp_path / "dev", dark_s=0.05); acc.confirm_after_s = 0.2
    await acc.reboot(dark_s=0.05, activate_pending=False)
    await asyncio.sleep(0.5)
    assert acc.banks.state["unclean"] is False
    acc.close()
