"""device.py — the emulated accelerator endpoint: reads MCTP packets from a lane, answers the BMC,
and sends error reports. Plain English: the fake GPU's brain. Every raw frame in or out is reported to
a `tap` callback so the wire probe can record the exact bytes. Emulated, not real hardware."""
from __future__ import annotations
import asyncio, time
from typing import Callable
from . import mctp, pldm

Tap = Callable[[dict], None]


class Lane:
    """One transport: send/receive MCTP packets over an asyncio stream pair (serial socket today)."""
    def __init__(self, name: str, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, tap: Tap, kind: str = "serial"):
        self.name, self.reader, self.writer, self.tap, self.kind = name, reader, writer, tap, kind
        self.dec = mctp.FrameDecoder(); self.cut = False
        self.tx_frames = 0; self.rx_frames = 0

    def send_packet(self, p: mctp.Packet):
        raw = mctp.encode_frame(p.encode()) if self.kind == "serial" else p.encode()
        self.tx_frames += 1
        self.tap({"dir": "tx", "lane": self.name, "t": time.time(), "bytes": raw.hex(), "cut": self.cut})
        if self.cut:
            return                                   # cable cut: bytes go nowhere
        self.writer.write(raw)

    async def read_packets(self):
        while True:
            data = await self.reader.read(256)
            if not data:
                return
            if self.cut:
                continue                             # cable cut: bytes are lost
            self.tap({"dir": "rx", "lane": self.name, "t": time.time(), "bytes": data.hex(), "cut": False})
            pkts = self.dec.feed(data) if self.kind == "serial" else [data]
            for b in pkts:
                self.rx_frames += 1
                yield mctp.Packet.decode(b)


class Accelerator:
    def __init__(self, eid: int, bmc_eid: int, tap: Tap, tid: int = 0x20):
        self.eid, self.bmc_eid, self.tap = eid, bmc_eid, tap
        self.terminus = pldm.Terminus(tid)
        self.controls: dict[str, mctp.ControlResponder] = {}   # per lane: mctpd numbers each link separately
        self.lanes: dict[str, Lane] = {}
        self.reasm: dict[str, mctp.Reassembler] = {}
        self.instance = 0
        self.pending: dict[int, asyncio.Future] = {}
        self.tasks: list[asyncio.Task] = []

    def add_lane(self, lane: Lane):
        self.lanes[lane.name] = lane; self.reasm[lane.name] = mctp.Reassembler(); self.controls[lane.name] = mctp.ControlResponder()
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
            if not msg or msg[0] & 0x7F != mctp.MSG_PLDM:
                continue
            body = msg[1:]
            h = pldm.Header.decode(body)
            if h.request:
                resp = self.terminus.handle(body)
                if resp is not None:
                    self._send(lane, src, False, tag, pldm.mctp_msg(resp))
            else:
                fut = self.pending.pop(h.instance, None)
                if fut and not fut.done():
                    fut.set_result((lane.name, body))

    def eid_on(self, lane: Lane) -> int:
        """Our endpoint ID on this lane: the one mctpd assigned there, else the default."""
        return self.controls[lane.name].eid or self.eid

    def _send(self, lane: Lane, dest: int, to: bool, tag: int, message: bytes):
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
