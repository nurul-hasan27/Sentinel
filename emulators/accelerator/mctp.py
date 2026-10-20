"""mctp.py — MCTP serial framing (DSP0253) and the MCTP transport header (DSP0236).
Plain English: how bytes are wrapped to travel down a serial cable, and how a long message is cut
into 64-byte pieces and put back together. Written to match the Linux kernel driver
drivers/net/mctp/mctp-serial.c (GPL-2.0, read as a public spec; no code copied):
frame = 0x7E, rev(0x01), len, data (0x7E/0x7D escaped as 0x7D, byte^0x20), FCS hi, FCS lo, 0x7E,
FCS = crc_ccitt(init 0xFFFF, reflected, no final xor) over rev, len and the UNescaped data.
Why not pymctp's framing? It does not byte-stuff and does not set the length by default
(see docs/phases/P02-signal-lanes/LOG.md); pymctp stays as an independent oracle in tests."""
from __future__ import annotations
from dataclasses import dataclass

FLAG, ESC, REV = 0x7E, 0x7D, 0x01
BASE_MTU = 64          # MCTP baseline payload per packet
MSG_PLDM, MSG_CONTROL, MSG_SPDM = 0x01, 0x00, 0x05


def crc_ccitt_byte(crc: int, b: int) -> int:
    """Linux crc_ccitt semantics (CRC-16/MCRF4XX): poly 0x8408 reflected."""
    crc ^= b
    for _ in range(8):
        crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return crc & 0xFFFF


def fcs(data: bytes, init: int = 0xFFFF) -> int:
    for b in data:
        init = crc_ccitt_byte(init, b)
    return init


def encode_frame(packet: bytes) -> bytes:
    if len(packet) > BASE_MTU + 4:
        raise ValueError("MCTP packet longer than baseline MTU + header")
    crc = fcs(bytes([REV, len(packet)]) + packet)
    out = bytearray([FLAG, REV, len(packet)])
    for b in packet:
        if b in (FLAG, ESC):
            out += bytes([ESC, b & ~0x20 & 0xFF])
        else:
            out.append(b)
    out += bytes([crc >> 8, crc & 0xFF, FLAG])
    return bytes(out)


class FrameDecoder:
    """Streaming decoder; feed bytes, get (packet | None) results. Counts errors like the kernel does."""
    def __init__(self):
        self.state = "idle"; self.buf = bytearray(); self.length = 0; self.crc = 0
        self.rcvd = 0; self.pos = 0; self.esc = False; self.errors = 0

    def feed(self, data: bytes) -> list[bytes]:
        out = []
        for c in data:
            p = self._push(c)
            if p is not None:
                out.append(p)
        return out

    def _err(self):
        self.errors += 1; self.state = "err"

    def _push(self, c: int):
        s = self.state
        if s == "idle":
            if c == FLAG:
                self.state = "rev"
            return None
        if s == "err":
            if c == FLAG:
                self.state = "rev"          # a flag restarts the frame
            return None
        if s == "rev":
            if c == FLAG:
                return None                  # repeated flags
            if c != REV:
                self._err(); return None
            self.crc = crc_ccitt_byte(0xFFFF, c); self.state = "len"; return None
        if s == "len":
            self.length = c; self.crc = crc_ccitt_byte(self.crc, c); self.buf = bytearray(); self.esc = False
            self.state = "data" if c > 0 else "fcs1"; return None
        if s == "data":
            if c == ESC and not self.esc:
                self.esc = True; return None
            if self.esc:
                c |= 0x20; self.esc = False
            self.crc = crc_ccitt_byte(self.crc, c); self.buf.append(c)
            if len(self.buf) == self.length:
                self.state = "fcs1"
            return None
        if s == "fcs1":
            self.rcvd = c << 8; self.state = "fcs2"; return None
        if s == "fcs2":
            self.rcvd |= c; self.state = "end"; return None
        if s == "end":
            if c != FLAG:
                self._err(); return None
            self.state = "idle"
            if self.rcvd != self.crc:
                self.errors += 1; return None
            return bytes(self.buf)
        return None


# ---- MCTP transport header (4 bytes) -------------------------------------------------
@dataclass
class Packet:
    dest: int
    src: int
    som: bool
    eom: bool
    seq: int
    to: bool
    tag: int
    payload: bytes

    def encode(self) -> bytes:
        flags = (0x80 if self.som else 0) | (0x40 if self.eom else 0) | ((self.seq & 3) << 4) | (0x08 if self.to else 0) | (self.tag & 7)
        return bytes([0x01, self.dest, self.src, flags]) + self.payload

    @staticmethod
    def decode(b: bytes) -> "Packet":
        if len(b) < 4 or b[0] & 0x0F != 1:
            raise ValueError("not an MCTP v1 packet")
        f = b[3]
        return Packet(b[1], b[2], bool(f & 0x80), bool(f & 0x40), (f >> 4) & 3, bool(f & 0x08), f & 7, b[4:])


def fragment(dest: int, src: int, tag: int, to: bool, message: bytes) -> list[Packet]:
    """Cut a message into baseline-MTU packets with SOM/EOM and a rolling 2-bit sequence."""
    chunks = [message[i:i + BASE_MTU] for i in range(0, len(message), BASE_MTU)] or [b""]
    return [Packet(dest, src, i == 0, i == len(chunks) - 1, i & 3, to, tag, c) for i, c in enumerate(chunks)]


class Reassembler:
    """Per (src, tag) message reassembly. Returns (src, tag, to, message) when EOM arrives; drops bad sequences."""
    def __init__(self):
        self.parts: dict[tuple, tuple[int, bytearray]] = {}
        self.dropped = 0

    def add(self, p: Packet):
        key = (p.src, p.tag, p.to)
        if p.som:
            self.parts[key] = (p.seq, bytearray(p.payload))
        else:
            if key not in self.parts:
                self.dropped += 1; return None
            last, buf = self.parts[key]
            if p.seq != (last + 1) & 3:
                self.dropped += 1; del self.parts[key]; return None
            self.parts[key] = (p.seq, buf); buf += p.payload
        if p.eom:
            _, buf = self.parts.pop(key)
            return p.src, p.tag, p.to, bytes(buf)
        return None


# ---- MCTP control messages (DSP0236 section 12): answered by every endpoint -----------------
CTRL_SET_EID, CTRL_GET_EID, CTRL_GET_UUID, CTRL_GET_VERSION, CTRL_GET_MSG_TYPES = 0x01, 0x02, 0x03, 0x04, 0x05
CTRL_PREPARE_DISCOVERY, CTRL_ENDPOINT_DISCOVERY = 0x0B, 0x0C


class ControlResponder:
    """Answers the control commands mctpd uses to find and number an endpoint. Unknown commands get
    ERROR_UNSUPPORTED_CMD (0x05). `seen` records every command so real mctpd behaviour can be learned."""
    def __init__(self, uuid_bytes: bytes = bytes(range(16)), msg_types: tuple[int, ...] = (MSG_CONTROL, MSG_PLDM)):
        self.eid = 0; self.uuid = uuid_bytes; self.seen: list[int] = []; self.msg_types = tuple(msg_types)

    def handle(self, msg: bytes) -> bytes | None:
        """msg = MCTP message body starting with the type byte (0x00). Returns the response body, or None for a response."""
        if len(msg) < 3 or msg[0] & 0x7F != MSG_CONTROL:
            return None
        rq_d_inst, cmd = msg[1], msg[2]
        if not rq_d_inst & 0x80:
            return None                                         # a response, not a request
        self.seen.append(cmd)
        head = bytes([MSG_CONTROL, rq_d_inst & 0x1F, cmd])      # Rq=0, D=0, same instance and command
        body = msg[3:]
        if cmd == CTRL_SET_EID and len(body) >= 2:
            self.eid = body[1]
            return head + bytes([0x00, 0x00, self.eid, 0x00])     # cc ok, accepted, EID setting, pool size 0
        if cmd == CTRL_GET_EID:
            return head + bytes([0x00, self.eid, 0x00, 0x00])     # simple endpoint, dynamic EID, medium info 0
        if cmd == CTRL_GET_UUID:
            return head + bytes([0x00]) + self.uuid
        if cmd == 0x04:                                        # Get MCTP Version Support: 1.3.1 for any type
            return head + bytes([0x00, 0x01, 0xF1, 0xF3, 0xF1, 0x00])
        if cmd == CTRL_GET_MSG_TYPES:
            return head + bytes([0x00, len(self.msg_types), *self.msg_types])
        if cmd in (CTRL_PREPARE_DISCOVERY, CTRL_ENDPOINT_DISCOVERY):
            return head + bytes([0x00])
        return head + bytes([0x05])
