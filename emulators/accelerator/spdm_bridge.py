"""spdm_bridge.py — carries SPDM messages from an MCTP lane to a pretend SPDM device (DMTF spdm-emu responder).
Plain English: the BMC asks the accelerator "who are you, prove it" using MCTP message type 5. This forwards each
question to the pretend device's brain (which lives in a separate program) and sends its answer back down the cable.
Framing is spdm-emu's socket protocol: [command u32][transport u32][size u32][data], all big-endian, transport 1 = MCTP,
data = MCTP message body (type byte 0x05 + SPDM message). Emulated, not real hardware."""
from __future__ import annotations
import asyncio, struct, time
from typing import Callable

MSG_SPDM = 0x05
CMD_NORMAL = 0x0001
TRANSPORT_MCTP = 0x01
Tap = Callable[[dict], None]


class SpdmBridge:
    def __init__(self, host: str, port: int, identity: str = "genuine", tap: Tap | None = None, timeout: float = 5.0):
        self.host, self.port, self.identity, self.tap, self.timeout = host, port, identity, tap, timeout
        self.reader: asyncio.StreamReader | None = None
        self.writer: asyncio.StreamWriter | None = None
        self._lock = asyncio.Lock()
        self.requests = 0

    async def _connect(self):
        if self.writer is None or self.writer.is_closing():
            self.reader, self.writer = await asyncio.open_connection(self.host, self.port)

    async def request(self, mctp_msg: bytes) -> bytes | None:
        """mctp_msg = type byte 0x05 + SPDM request. Returns the same kind of body for the response, or None if the
        device did not answer (the BMC will time out, exactly like a silent real device)."""
        async with self._lock:
            try:
                await self._connect()
                assert self.reader and self.writer
                self.writer.write(struct.pack(">III", CMD_NORMAL, TRANSPORT_MCTP, len(mctp_msg)) + mctp_msg)
                await self.writer.drain()
                t0 = time.monotonic()
                hdr = await asyncio.wait_for(self.reader.readexactly(12), self.timeout)
                cmd, transport, size = struct.unpack(">III", hdr)
                data = await asyncio.wait_for(self.reader.readexactly(size), self.timeout) if size else b""
            except (OSError, asyncio.IncompleteReadError, asyncio.TimeoutError):
                await self.close()
                self._tap("error", mctp_msg, b"")
                return None
            self.requests += 1
            self._tap("ok", mctp_msg, data, ms=int((time.monotonic() - t0) * 1000))
            return data if data and data[0] & 0x7F == MSG_SPDM else None

    def _tap(self, outcome: str, req: bytes, resp: bytes, ms: int = 0):
        if self.tap:
            self.tap({"dir": "spdm", "identity": self.identity, "outcome": outcome, "t": time.time(), "request": req.hex(), "response": resp.hex(), "ms": ms})

    async def close(self):
        if self.writer is not None:
            try:
                self.writer.close(); await self.writer.wait_closed()
            except OSError:
                pass
        self.reader = self.writer = None
