"""banks.py — the accelerator's two firmware banks (A and B) and the firmware image format.
Plain English: the fake GPU keeps two copies of its firmware. An update is written into the bank that is NOT running, checked,
and only then does the device switch to it. If the new one is bad (or power fails half way) the old bank is still there.
Image format "SENTFW1" (ours, test only): magic(8) | version(16, ascii, zero padded) | meas_xor(1) | flags(1: bit0 = needs a device reset to take effect, bit1 = this firmware hangs a few seconds after it starts) | reserved(6) | payload | sha256(all before).
`meas_xor` is what this firmware makes the device's SPDM measurements look like (0 = the genuine sample values), so a changed
firmware really changes what the trust plane sees. Emulated, not real hardware. Docs: docs/adr/0028-device-side-firmware-and-banks.md."""
from __future__ import annotations
import hashlib, time, json, os, tempfile
from pathlib import Path

MAGIC = b"SENTFW1\0"
HDR = 32
MAX_IMAGE = 1024 * 1024        # the pretend device accepts images up to 1 MiB (P07a timing runs use up to 256 KiB payloads)
OK, VERIFY_FAIL, INCOMPLETE = 0x00, 0x01, 0x04          # PLDM VerifyComplete result values (DSP0267)


def stamp_of(version: str) -> int:
    """Comparison stamp from "major.minor.patch": 1.1.0 -> 10100."""
    a = (version.split(".") + ["0", "0", "0"])[:3]
    try:
        return int(a[0]) * 10000 + int(a[1]) * 100 + int(a[2])
    except ValueError:
        return 0        # no readable version (a damaged running bank): stamp 0, so any image counts as newer


def build_image(version: str, meas_xor: int = 0, payload_size: int = 16 * 1024, seed: str = "", needs_reset: bool = False, hangs: bool = False) -> bytes:
    body = MAGIC + version.encode().ljust(16, b"\0") + bytes([meas_xor & 0xFF, (1 if needs_reset else 0) | (2 if hangs else 0)]) + bytes(6)
    h, pay = hashlib.sha256((seed or version).encode()), bytearray()
    while len(pay) < payload_size:
        h = hashlib.sha256(h.digest()); pay += h.digest()
    body += bytes(pay[:payload_size])
    return body + hashlib.sha256(body).digest()


def parse_image(img: bytes) -> dict | None:
    """Header fields if `img` is a well-formed image whose trailing digest matches, else None."""
    if len(img) < HDR + 32 or img[:8] != MAGIC or hashlib.sha256(img[:-32]).digest() != img[-32:]:
        return None
    return {"version": img[8:24].rstrip(b"\0").decode(errors="replace"), "meas_xor": img[24], "needs_reset": bool(img[25] & 1), "hangs": bool(img[25] & 2), "size": len(img), "digest": hashlib.sha256(img).hexdigest()}


class Banks:
    permit_pub: bytes | None = None   # the Coordinator's public key: with it set, the device switches to a stored image only on a valid permit (permit.py)

    def __init__(self, state_dir: str | os.PathLike | None = None, version: str = "1.0.0", meas_xor: int = 0):
        self.dir = Path(state_dir) if state_dir else Path(tempfile.mkdtemp(prefix="sentinel-banks-"))
        self.dir.mkdir(parents=True, exist_ok=True)
        self.xfer: bytearray | None = None; self.xfer_size = 0
        if (self.dir / "state.json").exists():
            self.state = json.loads((self.dir / "state.json").read_text())
        else:
            self.state = {"active": "A", "pending": None, "boots": 0, "events": [], "unclean": False}
            self._put("A", build_image(version, meas_xor)); self._save()
        self.events: list[dict] = []          # what the device itself noticed (healing, refusals): shown by the blocks
        self.listener = None                  # optional callable(dict): told about each event as it happens

    # ---- storage ----
    def _path(self, b: str) -> Path: return self.dir / f"bank-{b.lower()}.bin"
    def _put(self, b: str, img: bytes): self._path(b).write_bytes(img)
    def _get(self, b: str) -> bytes: return self._path(b).read_bytes() if self._path(b).exists() else b""
    def _save(self): (self.dir / "state.json").write_text(json.dumps(self.state))
    def other(self, b: str | None = None) -> str: return "B" if (b or self.state["active"]) == "A" else "A"
    def info(self, b: str) -> dict | None: return parse_image(self._get(b))
    @property
    def active(self) -> str: return self.state["active"]
    def active_info(self) -> dict: return self.info(self.active) or {"version": "", "meas_xor": 0, "size": 0, "digest": ""}
    @property
    def version(self) -> str: return self.active_info()["version"]
    @property
    def pending(self) -> str | None: return self.state["pending"]
    def pending_info(self) -> dict | None: return self.info(self.pending) if self.pending else None
    def _note(self, kind: str, text: str, **kw):
        ev = {"kind": kind, "text": text, **kw}; self.events.append(ev)
        if self.listener: self.listener(ev)

    # ---- an update (all into the bank that is not running) ----
    def begin(self, size: int) -> bool:
        if size < HDR + 32 or size > MAX_IMAGE:
            return False
        self.xfer, self.xfer_size = bytearray(), size
        if self.state["pending"] == self.other():
            self.state["pending"] = None; self._save()       # a new transfer replaces an older staged image
        return True

    def write(self, offset: int, data: bytes) -> bool:
        if self.xfer is None or offset != len(self.xfer) or offset + len(data) > self.xfer_size:
            return False
        self.xfer += data; return True

    def verify(self) -> int:
        if self.xfer is None or len(self.xfer) != self.xfer_size:
            return INCOMPLETE
        if parse_image(bytes(self.xfer)) is None:
            self._note("refused", "the image failed its integrity check (bad magic or digest); the running bank was not touched")
            self._drop_permit("the image failed its check")
            return VERIFY_FAIL
        return OK

    def apply(self) -> int:
        """Commit the verified image to the inactive bank and mark it pending (it runs only after the next boot / activation)."""
        if self.xfer is None or parse_image(bytes(self.xfer)) is None:
            return VERIFY_FAIL
        tgt = self.other(); self._put(tgt, bytes(self.xfer)); self.state["pending"] = tgt; self._save()
        self.xfer = None; self._note("staged", f"image {self.info(tgt)['version']} stored in bank {tgt}", bank=tgt)
        return OK

    def abort(self):
        self.xfer = None
        self._drop_permit("the update was cancelled")

    def power_loss(self):
        """Power fails mid-transfer: the half-written data is simply gone; the running bank was never touched."""
        self.xfer = None; self._note("power-loss", "power lost during a transfer; the transfer is discarded")
        self._drop_permit("power was lost during the transfer")

    # ---- the activation permit (design demonstration, see permit.py) ----
    def receive_permit(self, token: bytes, now: float | None = None) -> tuple[bool, str]:
        """The BMC hands over a permit. It is kept until the device's next start-up (used or not) and can be used once."""
        from . import permit
        if self.permit_pub is None:
            return False, "no-policy"
        fields, why = permit.check(self.permit_pub, token, time.time() if now is None else now, self.state.get("used_nonces", []))
        if fields is None:
            self._note("permit-refused", f"a permit was refused ({why}); the device ignores it", why=why)
            return False, why
        self.state["permit"] = fields; self._save()
        self._note("permit-received", f"a {fields['kind']} permit was accepted for the next start-up", permit_kind=fields["kind"])
        return True, "ok"

    def _take_permit(self, now: float | None = None) -> dict | None:
        """At a start-up: a stored permit is used up now (valid or not for what happens next: it never carries over to a later start-up).
        A permit that has outlived its lifetime by this start-up is void (it was only checked when it arrived before)."""
        from . import permit
        pm = self.state.pop("permit", None)
        if pm:
            used = self.state.setdefault("used_nonces", []); used.append(pm["nonce"]); del used[:-64]
            if not permit.still_good(pm, time.time() if now is None else now):
                self._note("permit-expired", "a permit was waiting but it had expired by this start-up; it is void", permit_kind=pm["kind"])
                return None
        return pm

    def _drop_permit(self, why: str):
        """A failed or cancelled transfer takes any waiting permit with it: the permit was for that update."""
        pm = self.state.pop("permit", None)
        if pm:
            self._save(); self._note("permit-dropped", f"a waiting permit was discarded ({why})", permit_kind=pm["kind"])

    # ---- boot: choose the bank to run ----
    def boot(self, activate_pending: bool = True) -> dict:
        """Start-up decision. Returns {active, version, healed(bool), switched(bool)}.
        With a permit policy (permit_pub set) a stored image is only started on a valid permit; the damaged-running-bank self-repair never starts an
        image that was stored but never started (it would be an update nobody allowed)."""
        st = self.state; switched = healed = False
        permit = self._take_permit() if self.permit_pub is not None else None
        if activate_pending and st["pending"] and not self.info(st["pending"]):
            self._note("refused", f"the image waiting in bank {st['pending']} failed its check at boot; it is ignored and the running firmware stays", bank=st["pending"])
            st["pending"] = None
        if activate_pending and st["pending"] and self.info(st["pending"]):
            pend_digest = (self.info(st["pending"]) or {}).get("digest")
            if self.permit_pub is not None and permit is None:
                self._note("permit-missing", f"no valid permit: the image waiting in bank {st['pending']} is NOT started, the device keeps running {self.version}", bank=st["pending"])
            elif self.permit_pub is not None and permit.get("image") != pend_digest:
                self._note("permit-wrong-image", f"the permit names another image than the one waiting in bank {st['pending']}: NOT started, the device keeps running {self.version}", bank=st["pending"])
            else:
                st["active"], st["pending"] = st["pending"], None; switched = True
                if permit: self._note("permit-used", f"the {permit['kind']} permit allowed the switch", permit_kind=permit["kind"])
        if not self.info(st["active"]):                       # the running bank is damaged: use the other one if it is good
            alt = self.other(st["active"])
            if self.info(alt) and self.permit_pub is not None and st["pending"] == alt:
                self._note("heal-refused", f"bank {st['active']} failed its check but bank {alt} holds an image that was never started and has no permit: starting recovery mode instead", bank=alt)
                st["unclean"] = True                           # recovery mode: the boot ROM answers firmware updates only
            elif self.info(alt):
                self._note("healed", f"bank {st['active']} failed its check at boot; running from bank {alt} instead", bank=alt)
                st["active"], st["pending"] = alt, None; healed = True
        # boot confirmation: the firmware must run healthily for a while (confirm_boot) or the next start finds the flag still set and
        # enters recovery mode (the boot ROM answers firmware updates, the firmware does not run). Standard A/B pattern.
        if switched or healed:
            st["unclean"] = False                          # a fresh image (or the repaired choice) starts a fresh confirmation
        recovery = bool(st.get("unclean"))
        if recovery:
            self._note("recovery", "the previous start never confirmed itself: the device starts in recovery mode (it answers firmware updates only)")
        st["unclean"] = True
        st["boots"] += 1; self._save()
        return {"active": st["active"], "version": self.version, "healed": healed, "switched": switched, "meas_xor": self.active_info()["meas_xor"], "recovery": recovery}

    def confirm_boot(self):
        self.state["unclean"] = False; self._save()

    # ---- faults used by fault/corrupt-image ----
    def corrupt(self, bank: str, nbytes: int = 4):
        img = bytearray(self._get(bank))
        if img:
            for i in range(nbytes): img[HDR + 17 + i * 7 % max(1, len(img) - HDR - 40)] ^= 0xA5
            self._put(bank, bytes(img))
