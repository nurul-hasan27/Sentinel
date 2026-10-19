"""cper.py — build and decode CPER records (UEFI spec Appendix N) for the emulated accelerator.
Plain English: a CPER is the standard "incident report" a device sends when hardware misbehaves. This module
makes small, deterministic sample reports (HBM memory error, PCIe error, corrected cache error) and can read
any of them back into named fields with byte positions, so the console can show "these bytes mean this".
Layouts: UEFI CPER header/section descriptor; AMD GPU non-standard section from the public Linux header
drivers/gpu/drm/amd/include/amd_cper.h (MIT). All values are SAMPLE data from a simulated device.
No AMD-internal information is used (clean room)."""
from __future__ import annotations
import struct, uuid
from dataclasses import dataclass

SEV_NONFATAL_UNCORRECTED, SEV_FATAL, SEV_CORRECTED = 0, 1, 2
SEV_NAMES = {0: "non-fatal uncorrected", 1: "fatal", 2: "corrected", 3: "informational"}

G_NOTIFY_MCE = uuid.UUID("E8F56FFE-919C-4cc5-BA88-65ABE14913BB")
G_NOTIFY_CMC = uuid.UUID("2DCE8BB1-BDD7-450e-B9AD-9CF4EBD4F890")
G_AMD_GPU_NONSTD = uuid.UUID("32AC0C78-2623-48F6-81A2-AC691780551D")
G_PCIE = uuid.UUID("D995E954-BBC1-430F-AD91-B44DCB3C6F35")
SECTION_NAMES = {G_AMD_GPU_NONSTD: "AMD GPU non-standard error", G_PCIE: "PCI Express error"}

HDR_LEN, DESC_LEN = 128, 72
RECORDS = ("hbm_uncorrectable", "pcie_aer", "cache_corrected")


def _guid(u: uuid.UUID) -> bytes:
    return u.bytes_le                         # UEFI GUIDs are mixed-endian == uuid bytes_le


def _fixed(s: str, n: int) -> bytes:
    return s.encode()[:n].ljust(n, b"\0")


def _bcd(n: int) -> int:
    return ((n // 10) << 4) | (n % 10)


def _timestamp(ts: tuple[int, int, int, int, int, int]) -> bytes:
    y, mo, d, h, mi, s = ts                   # UEFI N.2.1: BCD fields (found via libcper oracle: binary was misread)
    return bytes([_bcd(s), _bcd(mi), _bcd(h), 1, _bcd(d), _bcd(mo), _bcd(y % 100), _bcd(y // 100)])


def amd_nonstd_section(*, ctx_regs: dict[int, int], apic_id: int = 0, fw_id: str = "SIM-ACCEL-FW-1.0",
                       ms_chk: int = 0) -> bytes:
    """272 bytes: header(64) + error info(64) + context(144). ctx_regs: ACA register index -> u32 (see amd_cper.h)."""
    hdr = struct.pack("<QQ", 0x1 | 0x2 | (1 << 2) | (1 << 8), apic_id) + _fixed(fw_id, 48)   # apic, fw_id valid; 1 info, 1 ctx
    info = _guid(uuid.UUID("00000000-0000-0000-0000-000000000000")) + struct.pack("<QQQQQQ", 0, ms_chk, 0, 0, 0, 0)
    regs = [0] * 32
    for k, v in ctx_regs.items():
        regs[k] = v & 0xFFFFFFFF
    ctx = struct.pack("<HHIQ", 0x0002, 128, 0, 0) + struct.pack("<32I", *regs)    # reg_ctx_type 2 = MSR-like, 128-byte array
    assert len(hdr) == 64 and len(info) == 64 and len(ctx) == 144
    return hdr + info + ctx


def pcie_section(*, vendor: int, device: int, status: int, port_type: int = 0, uncorr_status: int = 0) -> bytes:
    """208 bytes, UEFI N.2.7 layout (only a few fields filled)."""
    valid = 0x1 | 0x2 | 0x4 | 0x8 | (1 << 6)    # port type, version, command/status, device id, AER info
    b = struct.pack("<QIBBH", valid, port_type, 0, 2, 0)                     # version: minor 0, major 2
    b += struct.pack("<HHI", 0x0006, status & 0xFFFF, 0)                              # command, status, reserved
    b += struct.pack("<HH3sBBHBBHB", vendor, device, b"\x00\x00\x03", 0, 0, 0, 1, 0, 0, 0)   # device id (16 bytes)
    b += struct.pack("<Q", 0x0123456789ABCDEF)                                        # serial number
    b += struct.pack("<I", 0)                                                         # bridge control/status
    b += bytes(60)                                                                    # PCIe capability structure
    aer = bytearray(96); struct.pack_into("<I", aer, 4, uncorr_status)                # AER uncorrectable status
    b += bytes(aer)
    assert len(b) == 208, len(b)
    return b


@dataclass
class Sample:
    name: str
    plain: str
    severity: int
    notify: uuid.UUID
    sec_type: uuid.UUID
    section: bytes


def sample(name: str) -> Sample:
    if name == "hbm_uncorrectable":
        # MCA-style status: VAL(63) UC(61) EN(60) ADDRV(58) -> hi dword 0xB4000000; synthetic address/IPID/syndrome
        regs = {2: 0x00000000, 3: 0xB4000000, 4: 0x1F40_0000, 5: 0x0000_0001, 10: 0x0000_0000, 11: 0x0096_0F00, 12: 0xDEAD_0001, 13: 0}
        return Sample(name, "A memory stack on the accelerator (HBM) had an uncorrectable error: data could not be repaired.",
                      SEV_FATAL, G_NOTIFY_MCE, G_AMD_GPU_NONSTD, amd_nonstd_section(ctx_regs=regs, ms_chk=0x0000_0001))
    if name == "cache_corrected":
        regs = {2: 0x00000000, 3: 0x9C000000, 4: 0x0000_2000, 5: 0, 10: 0, 11: 0x0095_0F00, 12: 0x0000_0042, 13: 0}
        return Sample(name, "A cache line had a bit error that the hardware repaired by itself.", SEV_CORRECTED, G_NOTIFY_CMC,
                      G_AMD_GPU_NONSTD, amd_nonstd_section(ctx_regs=regs))
    if name == "pcie_aer":
        return Sample(name, "The PCIe link to the accelerator reported an uncorrectable transaction-layer error.",
                      SEV_NONFATAL_UNCORRECTED, G_NOTIFY_MCE, G_PCIE, pcie_section(vendor=0x1002, device=0x74A1, status=0x0010, uncorr_status=0x4000))
    raise ValueError(f"unknown record {name!r}; choose from {RECORDS}")


def build_record(name: str, seq: int = 0, ts: tuple = (2026, 10, 20, 12, 0, 0)) -> bytes:
    s = sample(name)
    off = HDR_LEN + DESC_LEN
    desc = struct.pack("<IIBBBBI", off, len(s.section), 1, 0x22, 0, 0, 0x1) + _guid(s.sec_type) + bytes(16) + struct.pack("<I", s.severity) + bytes(20)
    assert len(desc) == DESC_LEN
    total = off + len(s.section)
    hdr = (b"CPER" + struct.pack("<HIHII", 0x0100, 0xFFFFFFFF, 1, s.severity, 0x2) + struct.pack("<I", total) + _timestamp(ts)
           + _fixed("SIM-PLATFORM", 16) + bytes(16) + _fixed("sentinel-sim", 16) + _guid(s.notify)
           + struct.pack("<Q", seq) + struct.pack("<IQ", 0, 0) + bytes(12))
    assert len(hdr) == HDR_LEN, len(hdr)
    return hdr + desc + s.section


# ---------------------------------------------------------------- decoder ---------
@dataclass
class Field:
    name: str
    value: object
    byte_range: tuple[int, int] | None


def decode_record(b: bytes) -> list[Field]:
    """Decode header, descriptors and known sections into named fields with [first,last] byte offsets."""
    f: list[Field] = []
    def add(name, value, a, n): f.append(Field(name, value, (a, a + n - 1)))
    if len(b) < HDR_LEN or b[:4] != b"CPER":
        raise ValueError("not a CPER record (signature)")
    rev, sig_end, sec_cnt, sev, valid, rec_len = struct.unpack_from("<HIHIII", b, 4)
    add("signature", "CPER", 0, 4); add("revision", f"0x{rev:04x}", 4, 2); add("section_count", sec_cnt, 10, 2)
    add("severity", SEV_NAMES.get(sev, sev), 12, 4); add("record_length", rec_len, 20, 4)
    sec, mi, h, _, d, mo, yy, cc = (((x >> 4) * 10) + (x & 15) for x in b[24:32])   # BCD
    add("timestamp", f"{cc:02d}{yy:02d}-{mo:02d}-{d:02d} {h:02d}:{mi:02d}:{sec:02d}", 24, 8)
    add("platform_id", b[32:48].rstrip(b"\0").decode(errors="replace"), 32, 16)
    add("creator_id", b[64:80].rstrip(b"\0").decode(errors="replace"), 64, 16)
    notify = uuid.UUID(bytes_le=b[80:96]); add("notification_type", {G_NOTIFY_MCE: "MCE", G_NOTIFY_CMC: "CMC"}.get(notify, str(notify)), 80, 16)
    add("record_id", struct.unpack_from("<Q", b, 96)[0], 96, 8)
    for i in range(sec_cnt):
        o = HDR_LEN + i * DESC_LEN
        s_off, s_len, rmin, rmaj, _v, _r, flags = struct.unpack_from("<IIBBBBI", b, o)
        st = uuid.UUID(bytes_le=b[o + 16:o + 32]); ssev = struct.unpack_from("<I", b, o + 48)[0]
        add(f"section[{i}].type", SECTION_NAMES.get(st, str(st)), o + 16, 16)
        add(f"section[{i}].offset", s_off, o, 4); add(f"section[{i}].length", s_len, o + 4, 4)
        add(f"section[{i}].severity", SEV_NAMES.get(ssev, ssev), o + 48, 4)
        sec_b = b[s_off:s_off + s_len]
        if st == G_AMD_GPU_NONSTD and len(sec_b) >= 272:
            fw = sec_b[16:64].rstrip(b"\0").decode(errors="replace"); add(f"section[{i}].firmware_id", fw, s_off + 16, 48)
            regs = struct.unpack_from("<32I", sec_b, 128 + 16)
            ctx = s_off + 128 + 16
            status = (regs[3] << 32) | regs[2]
            add(f"section[{i}].aca_status", f"0x{status:016x}", ctx + 8, 8)
            add(f"section[{i}].status.valid", bool(status >> 63 & 1), ctx + 12, 4)
            add(f"section[{i}].status.uncorrected", bool(status >> 61 & 1), ctx + 12, 4)
            add(f"section[{i}].address", f"0x{(regs[5] << 32) | regs[4]:x}", ctx + 16, 8)
            add(f"section[{i}].ipid", f"0x{(regs[11] << 32) | regs[10]:016x}", ctx + 40, 8)
            add(f"section[{i}].syndrome", f"0x{(regs[13] << 32) | regs[12]:x}", ctx + 48, 8)
        elif st == G_PCIE and len(sec_b) >= 208:
            vendor, device = struct.unpack_from("<HH", sec_b, 24)
            add(f"section[{i}].pcie_vendor_id", f"0x{vendor:04x}", s_off + 24, 2); add(f"section[{i}].pcie_device_id", f"0x{device:04x}", s_off + 26, 2)
            add(f"section[{i}].aer_uncorrectable_status", f"0x{struct.unpack_from('<I', sec_b, 112 + 4)[0]:08x}", s_off + 116, 4)
    return f
