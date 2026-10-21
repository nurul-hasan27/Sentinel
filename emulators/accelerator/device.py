"""device.py — the emulated accelerator endpoint: reads MCTP packets from a lane, answers the BMC,
and sends error reports. Plain English: the fake GPU's brain. Every raw frame in or out is reported to
a `tap` callback so the wire probe can record the exact bytes. Emulated, not real hardware."""
from __future__ import annotations
import asyncio, hashlib, struct, time
from typing import Callable
from . import mctp, pldm
from .spdm_bridge import SpdmBridge

Tap = Callable[[dict], None]


class Lane:
    """One transport. kind:
       serial - MCTP packets in DSP0253 frames over a UART socket (we fragment/reassemble);
       i2c    - whole MCTP messages in records over a socket to the QEMU mctp-i2c-bridge (QEMU does the I2C framing);
       usb    - MCTP packets wrapped in DSP0283 transfers [id 0x1ab4, rsvd, len] over a socket to the QEMU usb-mctp device."""
    def __init__(self, name: str, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, tap: Tap, kind: str = "serial"):
        self.pldm_requests: list[tuple[int, int]] = []     # PLDM (type, command) the BMC asked on THIS lane: tells when it finished discovering the device here
        self.name, self.reader, self.writer, self.tap, self.kind = name, reader, writer, tap, kind
        self.dec = mctp.FrameDecoder(); self.cut = False
        self.tx_frames = 0; self.rx_frames = 0
        self._buf = bytearray()

    def _write(self, raw_for_tap: bytes, wire: bytes):
        self.tx_frames += 1
        self.tap({"dir": "tx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": raw_for_tap.hex(), "cut": self.cut})
        if not self.cut:                              # cable cut: bytes go nowhere
            self.writer.write(wire)

    def send_packet(self, p: mctp.Packet):
        pkt = p.encode()
        if self.kind == "serial":
            raw = mctp.encode_frame(pkt); self._write(raw, raw)
        elif self.kind == "usb":
            xfer = bytes([0x1A, 0xB4, 0x00, len(pkt) + 4]) + pkt
            self._write(pkt, struct.pack(">H", len(xfer)) + xfer)
        else:
            raise RuntimeError("i2c lanes send whole messages: use send_message")

    def send_message(self, dest: int, src: int, to: bool, tag: int, message: bytes):
        """i2c lane: one record per MCTP message; the QEMU model fragments it and adds I2C framing/PEC."""
        flags = (0x08 if to else 0) | (tag & 7)
        rec = bytes([0xA5]) + struct.pack(">H", 3 + len(message)) + bytes([dest, src, flags]) + message
        self._write(mctp.Packet(dest, src, True, True, 0, to, tag, message).encode(), rec)

    async def read_packets(self):
        while True:
            data = await self.reader.read(1024)
            if not data:
                return
            if self.cut:
                continue                              # cable cut: bytes are lost
            if self.kind == "serial":
                # one tap per decoded MCTP packet (re-framed), so the wire trace and the pcap show what the BMC sent, not raw chunks
                for b in self.dec.feed(data):
                    self.rx_frames += 1
                    self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": mctp.encode_frame(b).hex(), "cut": False})
                    yield mctp.Packet.decode(b)
                continue
            self._buf += data
            while True:
                if self.kind == "i2c":
                    if len(self._buf) < 3: break
                    if self._buf[0] != 0xA5: del self._buf[0]; continue
                    rl = (self._buf[1] << 8) | self._buf[2]
                    if len(self._buf) < 3 + rl: break
                    peer, own, flags = self._buf[3], self._buf[4], self._buf[5]
                    msg = bytes(self._buf[6:3 + rl]); del self._buf[:3 + rl]
                    pkt = mctp.Packet(own, peer, True, True, 0, bool(flags & 0x08), flags & 7, msg)
                    self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": pkt.encode().hex(), "cut": False})
                    self.rx_frames += 1
                    yield pkt
                else:                                   # usb: [len16][transfer]; a transfer may carry several packets
                    if len(self._buf) < 2: break
                    ln = (self._buf[0] << 8) | self._buf[1]
                    if len(self._buf) < 2 + ln: break
                    xfer = bytes(self._buf[2:2 + ln]); del self._buf[:2 + ln]
                    while len(xfer) >= 4 and xfer[0] == 0x1A and xfer[1] == 0xB4:
                        plen = xfer[3] - 4
                        if plen < 4 or plen > len(xfer) - 4: break
                        raw = xfer[4:4 + plen]; xfer = xfer[4 + plen:]
                        self.tap({"dir": "rx", "lane": self.name, "kind": self.kind, "t": time.time(), "bytes": raw.hex(), "cut": False})
                        self.rx_frames += 1
                        yield mctp.Packet.decode(raw)


class Accelerator:
    def __init__(self, eid: int, bmc_eid: int, tap: Tap, tid: int = 0x20, spdm: SpdmBridge | None = None):
        self.eid, self.bmc_eid, self.tap = eid, bmc_eid, tap
        self.spdm = spdm                      # when set, the device also answers SPDM (MCTP message type 5) through this bridge
        self.terminus = pldm.Terminus(tid)
        self.controls: dict[str, mctp.ControlResponder] = {}   # per lane: mctpd numbers each link separately
        self.lanes: dict[str, Lane] = {}
        self.reasm: dict[str, mctp.Reassembler] = {}
        self.instance = 0
        self.pending: dict[int, asyncio.Future] = {}
        self.tasks: list[asyncio.Task] = []

    def add_lane(self, lane: Lane):
        self.lanes[lane.name] = lane; self.reasm[lane.name] = mctp.Reassembler(); self.controls[lane.name] = mctp.ControlResponder(uuid_bytes=bytes.fromhex(hashlib.sha256(("sentinel-accelerator/" + lane.name).encode()).hexdigest()[:32]), msg_types=(mctp.MSG_CONTROL, mctp.MSG_PLDM) + ((mctp.MSG_SPDM,) if self.spdm else ()))
        self.tasks.append(asyncio.create_task(self._serve(lane)))

    async def _serve(self, lane: Lane):
        async for p in lane.read_packets():
            done = self.reasm[lane.name].add(p)
            if not done:
                continue
            src, tag, to, msg = done
            if msg and msg[0] & 0x7F == mctp.MSG_CONTROL:
                ctl = self.controls[lane.name]
                resp = ctl.handle(msg)
                if resp is not None:
                    self._send(lane, src, False, tag, resp)
                continue
            if msg and msg[0] & 0x7F == mctp.MSG_SPDM and self.spdm is not None:
                if to:                                    # a request from the BMC: ask the pretend device, send its answer back
                    asyncio.create_task(self._answer_spdm(lane, src, tag, msg))
                continue
            if not msg or msg[0] & 0x7F != mctp.MSG_PLDM:
                continue
            body = msg[1:]
            h = pldm.Header.decode(body)
            if h.request:
                lane.pldm_requests.append((h.pldm_type, h.command))
                resp = self.terminus.handle(body)
                if resp is not None:
                    self._send(lane, src, False, tag, pldm.mctp_msg(resp))
            else:
                fut = self.pending.pop(h.instance, None)
                if fut and not fut.done():
                    fut.set_result((lane.name, body))

    async def _answer_spdm(self, lane: Lane, src: int, tag: int, msg: bytes):
        resp = await self.spdm.request(msg)
        if resp is not None:
            self._send(lane, src, False, tag, resp)

    def eid_on(self, lane: Lane) -> int:
        """Our endpoint ID on this lane: the one mctpd assigned there, else the default."""
        return self.controls[lane.name].eid or self.eid

    def _send(self, lane: Lane, dest: int, to: bool, tag: int, message: bytes):
        if lane.kind == "i2c":
            lane.send_message(dest, self.eid_on(lane), to, tag, message); return
        for p in mctp.fragment(dest, self.eid_on(lane), tag, to, message):
            lane.send_packet(p)

    async def send_cper(self, lane_name: str, cper: bytes, timeout: float = 2.0) -> dict:
        """Send one CPER event on a lane and wait for the PLDM response. Returns outcome details."""
        lane = self.lanes[lane_name]
        self.instance = (self.instance + 1) & 0x1F
        inst = self.instance
        fut = asyncio.get_running_loop().create_future(); self.pending[inst] = fut
        msg = pldm.mctp_msg(pldm.platform_event_request(inst, self.terminus.tid, cper))
        t0 = time.monotonic()
        self._send(lane, self.bmc_eid, True, inst & 7, msg)
        try:
            _, body = await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            self.pending.pop(inst, None)
            return {"ok": False, "lane": lane_name, "instance": inst, "reason": "timeout", "ms": int((time.monotonic() - t0) * 1000)}
        r = pldm.decode_platform_event_response(body)
        return {"ok": r["completion_code"] == pldm.CC_OK, "lane": lane_name, "instance": inst, "completion_code": r["completion_code"],
                "ms": int((time.monotonic() - t0) * 1000)}

    def close(self):
        for t in self.tasks: t.cancel()
