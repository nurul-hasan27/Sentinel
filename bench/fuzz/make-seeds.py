#!/usr/bin/env python3
"""make-seeds.py — write a few small, structurally plausible PLDM firmware-update package headers as fuzzing seeds (DSP0267 package header v1).
Plain English: random bytes almost never pass the first checks; these seeds do, so the fuzzer can wander into the deeper parsing code.
Usage: make-seeds.py <out-dir>"""
import struct, sys, zlib
from pathlib import Path
UUID_V1 = bytes([0xF0, 0x18, 0x87, 0x8C, 0xCB, 0x7D, 0x49, 0x43, 0x98, 0x00, 0xA0, 0x2F, 0x05, 0x9A, 0xCA, 0x02])


def header(n_records: int, n_components: int, bitmap_bits: int = 8, ver: bytes = b"1.0.0") -> bytes:
    nbytes = bitmap_bits // 8
    desc = struct.pack("<HH", 0x0000, 2) + b"\x86\x80"                      # initial descriptor: PCI vendor id (type 0), length 2
    recs = b""
    for _ in range(n_records):
        body = struct.pack("<BIBB", 1, 0, 1, len(ver)) + b"\x00" * 0 + b"\x01" * nbytes + b"\x00" * 0 + ver + desc + b""
        # record: length(2), descriptor count(1), update option flags(4), version string type(1), version string length(1), applicable components, [package data len(2)], version string, descriptors
        body = struct.pack("<BIBB", 1, 0, 1, len(ver)) + struct.pack("<H", 0) + b"\x01" * nbytes + ver + desc
        recs += struct.pack("<H", len(body) + 2) + body
    comps = b""
    for i in range(n_components):
        comps += struct.pack("<HHIHHIIBB", 0x000A, i, 0xFFFFFFFF, 0, 0, 0, 0, 1, len(ver))[:0]
        comps += struct.pack("<HHI", 0x000A, i, 0xFFFFFFFF) + struct.pack("<HI", 0, 0) + struct.pack("<II", 0, 64) + struct.pack("<B", 1) + struct.pack("<B", len(ver)) + ver
    fixed = UUID_V1 + b"\x01"
    rest = b"\x00" * 13 + struct.pack("<HBB", bitmap_bits, 1, len(ver)) + ver                 # release date(13) + bitmap bits + version string type/len + version
    area = struct.pack("<B", n_records) + recs + struct.pack("<H", n_components) + comps
    total = len(fixed) + 2 + len(rest) + len(area) + 4
    data = fixed + struct.pack("<H", total) + rest + area
    return data + struct.pack("<I", zlib.crc32(data) & 0xFFFFFFFF)


out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for name, args in {"empty": (0, 0), "one-device": (1, 0), "one-device-one-component": (1, 1), "two-devices-two-components": (2, 2)}.items():
    (out / f"seed-{name}").write_bytes(header(*args))
(out / "seed-uuid-only").write_bytes(UUID_V1 + b"\x01")
print("seeds:", sorted(p.name for p in out.iterdir()))
