"""fd.py — the accelerator as a PLDM firmware device (type 5), using libpldm's own responder through a thin C shim.
Plain English: the BMC's update agent talks DMTF's firmware-update protocol; libpldm answers it for us and calls back here to
store, check and activate the image in the two banks (banks.py). Emulated, not real hardware.
Library: bench/build-fd-lib.sh (Mac) builds libsentinel_fd; the shim is emulators/accelerator/fdshim/fd_shim.c.
Docs: docs/adr/0028-device-side-firmware-and-banks.md."""
from __future__ import annotations
import ctypes as C, os, sys
from pathlib import Path
from typing import Callable
from .banks import Banks, stamp_of

ROOT = Path(__file__).resolve().parents[2]
CLS_FIRMWARE, COMP_ID = 0x000A, 0x0001        # component classification "Firmware", our one component
CRC_OK, CRC_IDENTICAL, CRC_LOWER, CRC_NOT_SUPPORTED = 0x00, 0x01, 0x02, 0x06
PLDM_TYPE_FWUP = 0x05
ERR_IMAGE_CORRUPT, TRANSFER_OK = 0x02, 0x00

U8, U16, U32 = C.c_uint8, C.c_uint16, C.c_uint32
CB_DATA = C.CFUNCTYPE(U8, U32, C.POINTER(U8), U32)
CB_VERIFY = C.CFUNCTYPE(U8)
CB_APPLY = C.CFUNCTYPE(U8)
CB_ACT = C.CFUNCTYPE(U8, C.c_int, C.POINTER(U16))
CB_UPD = C.CFUNCTYPE(U8, C.c_int, U16, U16, U32, C.c_char_p, U32, U32)
CB_CANCEL = C.CFUNCTYPE(None)


class _Cb(C.Structure):
    _fields_ = [("data", CB_DATA), ("verify", CB_VERIFY), ("apply", CB_APPLY), ("activate", CB_ACT), ("update_component", CB_UPD), ("cancel", CB_CANCEL)]


def libpath() -> Path:
    for p in (os.environ.get("SENTINEL_FD_LIB"), str(ROOT / "bench/.cache/p07/libsentinel_fd.dylib"), str(ROOT / "bench/.cache/p07/libsentinel_fd.so")):
        if p and Path(p).exists():
            return Path(p)
    raise FileNotFoundError("firmware-device library not built: run bench/build-fd-lib.sh")


def available() -> bool:
    try: libpath(); return True
    except FileNotFoundError: return False


class FirmwareDevice:
    """One firmware device. `on_activate(info)` is called when the BMC asks for a self-contained activation: the caller decides what
    'the device restarts' means (go dark, restart the SPDM side …). `log(kind, text, **kw)` receives what the device noticed."""
    def __init__(self, banks: Banks, uuid: bytes, on_activate: Callable[[dict], None] | None = None,
                 log: Callable[..., None] | None = None, max_xfer: int = 0, activation_s: int = 3):
        lib = C.CDLL(str(libpath()))
        lib.sfd_new.restype = C.c_void_p
        lib.sfd_new.argtypes = [C.c_char_p, U16, U16, C.c_char_p, U32, C.POINTER(_Cb), U32]
        lib.sfd_handle.argtypes = [C.c_void_p, U8, C.c_char_p, C.c_size_t, C.c_char_p, C.POINTER(C.c_size_t)]
        lib.sfd_progress.argtypes = [C.c_void_p, C.c_char_p, C.POINTER(C.c_size_t), C.POINTER(U8)]
        lib.sfd_set_active.argtypes = [C.c_void_p, C.c_char_p, U32]
        lib.sfd_free.argtypes = [C.c_void_p]
        self.lib, self.banks, self.on_activate, self.log, self.activation_s = lib, banks, on_activate, log or (lambda *a, **k: None), activation_s
        self.stats = {"data_chunks": 0, "refused": 0, "activations": 0, "last_comp": None}
        self.last_tid = 0
        self.flip_at: int | None = None      # fault injection: flip one bit of the incoming image at this offset (once)
        self.cut_after_chunks: int | None = None   # fault injection: power fails after this many data chunks (once)
        self.on_cut = None
        self._cb = _Cb(CB_DATA(self._data), CB_VERIFY(self._verify), CB_APPLY(self._apply), CB_ACT(self._activate), CB_UPD(self._update), CB_CANCEL(self._cancel))
        self.h = lib.sfd_new(uuid, CLS_FIRMWARE, COMP_ID, banks.version.encode(), stamp_of(banks.version), C.byref(self._cb), max_xfer)
        if not self.h:
            raise RuntimeError("libpldm firmware device could not be created")
        self.sync()

    def sync(self):
        """Tell libpldm which version is running now (after a boot)."""
        self.lib.sfd_set_active(self.h, self.banks.version.encode(), stamp_of(self.banks.version))

    # ---- callbacks from libpldm ----
    def _update(self, update, cls, cid, stamp, ver, size, flags):
        v = (ver or b"").decode(errors="replace")
        if cls != CLS_FIRMWARE or cid != COMP_ID:
            return CRC_NOT_SUPPORTED
        force = bool(flags & 1)
        if not update:
            return CRC_OK        # PassComponentTable carries no force flag: the stamp rule is enforced at UpdateComponent
        if not force and stamp < stamp_of(self.banks.version):
            self.stats["refused"] += 1; self.log("refused", f"{v} is older than the running {self.banks.version}"); return CRC_LOWER
        if not force and stamp == stamp_of(self.banks.version) and v == self.banks.version and not self.banks.pending:
            self.stats["refused"] += 1; return CRC_IDENTICAL
        if update:
            self.stats["last_comp"] = {"version": v, "size": size, "force": force}
            if not self.banks.begin(size):
                self.stats["refused"] += 1; self.log("refused", f"image size {size} is not acceptable"); return CRC_NOT_SUPPORTED
            self.log("update-start", f"receiving {v} ({size} bytes) into bank {self.banks.other()}", version=v, size=size)
        return CRC_OK

    def _data(self, off, buf, ln):
        data = C.string_at(buf, ln)
        if self.flip_at is not None and off <= self.flip_at < off + ln:
            at = self.flip_at; b = bytearray(data); b[at - off] ^= 0x01; data = bytes(b); self.flip_at = None
            self.log("fault", f"one bit of the incoming image was flipped at offset {at}")
        ok = self.banks.write(off, data)
        if self.cut_after_chunks is not None and self.stats["data_chunks"] + 1 >= self.cut_after_chunks:
            self.cut_after_chunks = None
            if self.on_cut: self.on_cut()
        self.stats["data_chunks"] += 1
        return TRANSFER_OK if ok else ERR_IMAGE_CORRUPT

    def _verify(self): return self.banks.verify()
    def _apply(self): return self.banks.apply()
    def _cancel(self): self.banks.abort(); self.log("cancel", "update cancelled; the running bank was not touched")

    def _activate(self, self_contained, est):
        if not self.banks.pending:
            return 0x85                                  # PLDM_FWUP_INCOMPLETE_UPDATE: nothing was applied
        pend = self.banks.pending_info() or {}
        if pend.get("needs_reset"):
            self.log("waiting-for-reset", f"{pend.get('version')} needs a device reset to take effect; it stays in bank {self.banks.pending} until then", bank=self.banks.pending)
            return 0                                     # accepted, but the device does not switch: a reset (medium-specific) does
        est[0] = self.activation_s
        self.stats["activations"] += 1
        if self.on_activate: self.on_activate({"self_contained": bool(self_contained), "estimated_s": self.activation_s})
        return 0

    # ---- message plumbing ----
    def handle(self, pldm: bytes, tid: int = 0) -> bytes | None:
        """One PLDM message (request or response), no MCTP type byte. Returns the message to send back, if any."""
        self.last_tid = tid
        out = C.create_string_buffer(512); n = C.c_size_t(512)
        rc = self.lib.sfd_handle(self.h, tid, pldm, len(pldm), out, C.byref(n))
        if rc != 0: return None
        return out.raw[:n.value] if n.value else None

    def progress(self) -> tuple[int, bytes] | None:
        """Called about once a second (and after each response): the next request the device wants to send, with the target id."""
        out = C.create_string_buffer(512); n = C.c_size_t(512); tid = U8(0)
        rc = self.lib.sfd_progress(self.h, out, C.byref(n), C.byref(tid))
        return (tid.value, out.raw[:n.value]) if rc == 0 and n.value else None

    def close(self):
        if self.h: self.lib.sfd_free(self.h); self.h = None
