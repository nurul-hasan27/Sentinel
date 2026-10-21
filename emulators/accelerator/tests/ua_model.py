"""ua_model.py — a tiny PLDM firmware-update agent for tests (hand-encoded DSP0267 messages).
Plain English: stands in for the BMC's update agent so the device side can be tested on its own. libpldm's responder is the
judge of every message (it refuses malformed ones). The real agent, pldmd, is exercised on the BMC image."""
import struct
from accelerator import banks

T5 = 0x05


def hdr(rq, inst, cmd): return bytes([(0x80 if rq else 0) | (inst & 0x1F), T5, cmd])
def s(v: str): return bytes([1, len(v)]) + v.encode()


class Ua:
    def __init__(self, dev, tid=1, max_xfer=64):
        self.dev, self.tid, self.max_xfer, self.inst, self.log = dev, tid, max_xfer, 0, []

    def call(self, cmd, payload=b""):
        self.inst = (self.inst + 1) & 0x1F
        r = self.dev.handle(hdr(True, self.inst, cmd) + payload, self.tid)
        self.log.append((cmd, r)); return r

    def run_fd_requests(self, image, results):
        """Answer the device's own requests (RequestFirmwareData, TransferComplete, VerifyComplete, ApplyComplete) until it stops."""
        import time
        idle = 0
        while idle < 30:
            nxt = self.dev.progress()
            if not nxt:
                idle += 1; time.sleep(0.01); continue
            idle = 0
            msg = nxt[1]; cmd = msg[2]; inst = msg[0] & 0x1F; pl = msg[3:]
            if cmd == 0x15:                                        # RequestFirmwareData
                off, ln = struct.unpack("<II", pl[:8])
                data = (image[off:off + ln]).ljust(ln, b"\0") if off < len(image) else b""
                resp = hdr(False, inst, cmd) + b"\0" + data if off + ln <= len(image) + 63 else hdr(False, inst, cmd) + b"\x82"
            else:                                                  # Transfer/Verify/ApplyComplete
                results[cmd] = pl[0]
                resp = hdr(False, inst, cmd) + b"\0"
            out = self.dev.handle(resp, self.tid)
            if cmd == 0x18: return
            if cmd in (0x16, 0x17) and pl[0] != 0: return

    def update(self, image, version, activate="self", force=False, stamp=None):
        """Full flow. activate: "self" (self-contained), "manual" (ActivateFirmware without self-contained), None (stop before activation).
        Returns dict(results, codes)."""
        info = banks.parse_image(image) or {"version": version}
        stamp = banks.stamp_of(version) if stamp is None else stamp
        codes = {}
        r = self.call(0x10, struct.pack("<IHBH", self.max_xfer, 1, 1, 0) + s(version)); codes["request_update"] = r[3]
        if r[3] != 0: return {"codes": codes, "results": {}}
        r = self.call(0x13, bytes([5]) + struct.pack("<HHBI", 0x0A, 1, 0, stamp) + s(version)); codes["pass_component"] = (r[3], r[4], r[5])
        if r[3] != 0 or r[5] != 0:
            self.call(0x1D); return {"codes": codes, "results": {}}
        r = self.call(0x14, struct.pack("<HHBIII", 0x0A, 1, 0, stamp, len(image), 1 if force else 0) + s(version)); codes["update_component"] = (r[3], r[4], r[5])
        if r[3] != 0 or r[4] != 0:
            self.call(0x1D); return {"codes": codes, "results": {}}
        results = {}
        self.run_fd_requests(image, results)
        if results.get(0x18) == 0 and activate:
            r = self.call(0x1A, bytes([1 if activate == "self" else 0])); codes["activate"] = r[3]
        elif results.get(0x18) != 0:
            self.call(0x1D)
        return {"codes": codes, "results": results}
