"""pldm.py — PLDM message headers (DSP0240), discovery responders, and PlatformEventMessage (DSP0248).
Plain English: the "language" the accelerator speaks to the BMC: it answers the BMC's introduction questions
(who are you, what can you do) and sends error reports as CPER events (event class 0x07).
Layout matches libpldm (Apache-2.0, read as a public reference): CPER event data =
format_version(1), format_type(1: 0 = with CPER header), event_data_length(u16 LE), data."""
from __future__ import annotations
import struct
from dataclasses import dataclass

TYPE_BASE, TYPE_PLATFORM, TYPE_FWUP = 0x00, 0x02, 0x05
TYPE_OEM = 0x3F            # OEM type: carries the activation permit (command 0x01), see permit.py
CMD_OEM_PERMIT = 0x01
PERMIT_CC = {"no-policy": 0x84, "length": 0x81, "kind": 0x81, "ttl": 0x81, "signature": 0x82, "expired": 0x83, "future": 0x83, "replayed": 0x85, "command": 0x86}
FWUP_COMMANDS = (0x01, 0x02, 0x10, 0x13, 0x14, 0x1A, 0x1B, 0x1C, 0x1D)    # what a firmware device answers (UA-initiated, DSP0267)
CC_OK, CC_ERROR, CC_ERROR_INVALID_DATA, CC_UNSUPPORTED_CMD = 0x00, 0x01, 0x02, 0x05
EVENT_CPER = 0x07
CMD_PLATFORM_EVENT_MESSAGE = 0x0A


@dataclass
class Header:
    request: bool
    instance: int
    pldm_type: int
    command: int

    def encode(self) -> bytes:
        return bytes([(0x80 if self.request else 0) | (self.instance & 0x1F), self.pldm_type & 0x3F, self.command])

    @staticmethod
    def decode(b: bytes) -> "Header":
        if len(b) < 3:
            raise ValueError("short PLDM header")
        return Header(bool(b[0] & 0x80), b[0] & 0x1F, b[1] & 0x3F, b[2])


def mctp_msg(pldm: bytes) -> bytes:
    """Prefix the MCTP message-type byte (0x01 = PLDM, IC bit 0)."""
    return bytes([0x01]) + pldm


def request(instance: int, pldm_type: int, command: int, payload: bytes = b"") -> bytes:
    return Header(True, instance, pldm_type, command).encode() + payload


def encode_cper_event_data(cper: bytes, with_header: bool = True) -> bytes:
    return struct.pack("<BBH", 0x01, 0 if with_header else 1, len(cper)) + cper


def platform_event_request(instance: int, tid: int, cper: bytes) -> bytes:
    payload = bytes([0x01, tid, EVENT_CPER]) + encode_cper_event_data(cper)
    return request(instance, TYPE_PLATFORM, CMD_PLATFORM_EVENT_MESSAGE, payload)


def decode_platform_event_request(pldm: bytes) -> dict:
    h = Header.decode(pldm)
    fv, tid, ev_class = pldm[3], pldm[4], pldm[5]
    out = {"header": h, "format_version": fv, "tid": tid, "event_class": ev_class}
    if ev_class == EVENT_CPER:
        fver, ftype, ln = struct.unpack_from("<BBH", pldm, 6)
        out.update(cper_format_version=fver, cper_format_type=ftype, cper_length=ln, cper=pldm[10:10 + ln])
    return out


def decode_platform_event_response(pldm: bytes) -> dict:
    return {"header": Header.decode(pldm), "completion_code": pldm[3], "status": pldm[4] if len(pldm) > 4 else None}


def crc8(data: bytes) -> int:
    """PLDM transfer CRC (CRC-8, poly 0x07, init 0)."""
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def terminus_locator_pdr(tid: int, eid: int, handle: int = 1) -> bytes:
    """Minimal PDR type 1 (Terminus Locator, MCTP EID locator): 10-byte PDR header + 9 data bytes (DSP0248 §28)."""
    data = struct.pack("<HBBHBBB", 1, 1, tid, 0, 1, 1, eid)           # terminus handle, valid, TID, container, locator type MCTP, size 1, EID
    return struct.pack("<IBBHH", handle, 1, 1, 0, len(data)) + data


class Terminus:
    """Answers the BMC's discovery commands. Unknown commands get UNSUPPORTED_PLDM_CMD and are recorded
    (so pldmd's real behaviour can be learned and implemented step by step).
    pdr_mode: "locator" (default; one valid Terminus Locator PDR), "empty" (valid but zero-length GetPDR response; makes the
    pldmd of the first P02 image (OpenBMC master of 2026-10-19, pldm 71b1b2b675) crash with SEGV, kept to reproduce the finding), "error" (INVALID_RECORD_HANDLE)."""
    def __init__(self, tid: int = 0x20, pdr_mode: str | None = None, eid: int = 9):
        import os
        pdr_mode = pdr_mode or os.environ.get("SENTINEL_PDR_MODE", "locator")   # SENTINEL_PDR_MODE=empty reproduces the pldmd crash
        self.tid, self.pdr_mode, self.eid = tid, pdr_mode, eid
        self.event_receiver: tuple[int, int] | None = None
        self.fwup = False                  # set when the device is also a firmware-update device (type 5)
        self.seen: list[tuple[int, int]] = []

    def handle(self, pldm: bytes) -> bytes | None:
        """Return the PLDM response for a request, or None if `pldm` is not a request."""
        h = Header.decode(pldm)
        if not h.request:
            return None
        self.seen.append((h.pldm_type, h.command))
        body = pldm[3:]
        rh = Header(False, h.instance, h.pldm_type, h.command).encode()
        if h.pldm_type == TYPE_BASE:
            if h.command == 0x02:                                  # GetTID
                return rh + bytes([CC_OK, self.tid])
            if h.command == 0x01 and body:                         # SetTID
                self.tid = body[0]; return rh + bytes([CC_OK])
            if h.command == 0x04:                                  # GetPLDMTypes: base + platform
                bm = bytearray(8); bm[0] = (1 << TYPE_BASE) | (1 << TYPE_PLATFORM) | ((1 << TYPE_FWUP) if self.fwup else 0)
                return rh + bytes([CC_OK]) + bytes(bm)
            if h.command == 0x05 and body:                         # GetPLDMCommands for a type
                bm = bytearray(32)
                cmds = {TYPE_BASE: (0x01, 0x02, 0x03, 0x04, 0x05), TYPE_PLATFORM: (0x04, 0x0A, 0x50, 0x51), TYPE_FWUP: FWUP_COMMANDS if self.fwup else ()}.get(body[0], ())
                for c in cmds: bm[c // 8] |= 1 << (c % 8)
                return rh + bytes([CC_OK]) + bytes(bm)
            if h.command == 0x03:                                  # GetPLDMVersion: 1.x.x supported
                return rh + bytes([CC_OK]) + struct.pack("<I", 0) + bytes([0x05]) + bytes([0xF1, 0xF3, 0xF1, 0x00]) + struct.pack("<I", 0)
        if h.pldm_type == TYPE_PLATFORM:
            if h.command == 0x04 and len(body) >= 4:               # SetEventReceiver
                self.event_receiver = (body[1], body[2]); return rh + bytes([CC_OK])
            if h.command == 0x50:                                  # GetPDRRepositoryInfo
                n, size = (1, len(terminus_locator_pdr(self.tid, self.eid))) if self.pdr_mode == "locator" else (0, 0)
                return rh + bytes([CC_OK, 0]) + bytes(13) + bytes(13) + struct.pack("<III", n, size, size) + bytes([0])
            if h.command == 0x51:                                  # GetPDR
                if self.pdr_mode == "locator":
                    rec = terminus_locator_pdr(self.tid, self.eid)
                    return rh + bytes([CC_OK]) + struct.pack("<IIBH", 0, 0, 0x05, len(rec)) + rec + bytes([crc8(rec)])   # one part: START_AND_END + CRC
                if self.pdr_mode == "empty":
                    return rh + bytes([CC_OK]) + struct.pack("<IIBH", 0, 0, 0x05, 0) + bytes([0])
                return rh + bytes([0x82])                          # ERROR_INVALID_RECORD_HANDLE
        return rh + bytes([CC_UNSUPPORTED_CMD])
