"""spdm_shim.py — a test stand-in for the BMC's MCTP stack: it lets DMTF's own SPDM *requester* program talk to the
accelerator emulator through real MCTP packets and serial framing (fragmentation, reassembly, CRC), on the Mac, with
no BMC image. Plain English: the requester thinks it is talking over a normal socket; this shim cuts every SPDM
message into MCTP packets, sends them down a (fake) serial cable to the accelerator emulator, and puts the answers
back together. Used only by tests; the real thing is the BMC's spdmd on the image."""
from __future__ import annotations
import asyncio, struct
from emulators_path import mctp   # noqa: F401  (set up by the test module)

CMD_NORMAL, CMD_SHUTDOWN, CMD_TEST = 0x0001, 0xFFFE, 0xDEAD


class BmcShim:
    def __init__(self, lane_reader: asyncio.StreamReader, lane_writer: asyncio.StreamWriter, bmc_eid: int, dev_eid: int):
        self.r, self.w, self.bmc, self.dev = lane_reader, lane_writer, bmc_eid, dev_eid
        self.dec = mctp.FrameDecoder(); self.reasm = mctp.Reassembler(); self.tag = 0
        self.packets_out = 0; self.packets_in = 0; self.max_fragments = 0

    async def exchange(self, body: bytes, timeout: float = 5.0) -> bytes:
        self.tag = (self.tag + 1) & 7
        pk = mctp.fragment(self.dev, self.bmc, self.tag, True, body)
        self.max_fragments = max(self.max_fragments, len(pk))
        for p in pk:
            self.w.write(mctp.encode_frame(p.encode())); self.packets_out += 1
        await self.w.drain()
        async def _read():
            while True:
                data = await self.r.read(1024)
                if not data: raise ConnectionError("lane closed")
                for b in self.dec.feed(data):
                    self.packets_in += 1
                    done = self.reasm.add(mctp.Packet.decode(b))
                    if done and done[3] and done[3][0] & 0x7F == 0x05: return done[3]
        return await asyncio.wait_for(_read(), timeout)

    async def serve_requester(self, port: int) -> asyncio.AbstractServer:
        async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
            try:
                while True:
                    cmd, tr, size = struct.unpack(">III", await reader.readexactly(12))
                    data = await reader.readexactly(size) if size else b""
                    if cmd == CMD_SHUTDOWN: break
                    if cmd == CMD_TEST:                       # the emulator requester's "hello": answered here, never sent down the cable
                        hello = b"Server Hello!\x00"
                        writer.write(struct.pack(">III", CMD_TEST, tr, len(hello)) + hello); await writer.drain(); continue
                    if cmd != CMD_NORMAL: continue
                    resp = await self.exchange(data)
                    writer.write(struct.pack(">III", CMD_NORMAL, tr, len(resp)) + resp); await writer.drain()
            except (asyncio.IncompleteReadError, ConnectionError, asyncio.TimeoutError):
                pass
            finally:
                writer.close()
        return await asyncio.start_server(handle, "127.0.0.1", port)
