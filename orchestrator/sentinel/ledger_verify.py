"""ledger_verify.py — independent checker for the evidence ledger (written separately from the C++ writer on purpose).
Plain English: reads the ledger file the BMC wrote and re-does all the arithmetic itself: every fingerprint, every link
between lines, the combined fingerprint of all lines, and the signature on each checkpoint. It names the FIRST bad line
and says why. Optionally compares with a 'witness' kept outside the BMC (a copy of the last verified state), which also
catches deletions at the end and a forger who rewrote every fingerprint consistently.
Format: docs/adr/0012 (RFC 9162 hashing, C2SP signed-note checkpoints, Ed25519)."""
from __future__ import annotations
import base64, hashlib, json
from dataclasses import dataclass, field
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ZERO = "0" * 64


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entry_hash(e: dict) -> str:
    body = {k: v for k, v in e.items() if k != "hash"}
    return hashlib.sha256(b"\x00" + canonical(body).encode()).hexdigest()


def merkle_root(leaves: list[bytes]) -> bytes:
    if not leaves:
        return hashlib.sha256(b"").digest()
    if len(leaves) == 1:
        return leaves[0]
    k = 1
    while k * 2 < len(leaves):
        k *= 2
    return hashlib.sha256(b"\x01" + merkle_root(leaves[:k]) + merkle_root(leaves[k:])).digest()


def note_key_id(name: str, pub: bytes) -> bytes:
    return hashlib.sha256(name.encode() + b"\n\x01" + pub).digest()[:4]


def check_signed_note(note: str, pub: bytes) -> tuple[bool, str, int, str]:
    """Returns (ok, why, size, root_hex). `note` = text + blank line + one or more '— name sig' lines."""
    text, sep, sigs = note.partition("\n\n")
    if not sep:
        return False, "malformed note (no blank line before the signature)", 0, ""
    text += "\n"
    lines = text.split("\n")
    origin, size, root_b64 = lines[0], int(lines[1]), lines[2]
    for line in sigs.strip().splitlines():
        if not line.startswith("— "):
            continue
        _, name, blob = line.split(" ", 2)
        raw = base64.b64decode(blob)
        if raw[:4] != note_key_id(name, pub):
            continue
        try:
            Ed25519PublicKey.from_public_bytes(pub).verify(raw[4:], text.encode())
        except InvalidSignature:
            return False, "signature does not verify", size, base64.b64decode(root_b64).hex()
        return True, "", size, base64.b64decode(root_b64).hex()
    return False, "no signature by the pinned key", size, base64.b64decode(root_b64).hex()


@dataclass
class Result:
    ok: bool
    entries: int = 0
    first_bad_index: int | None = None
    reason: str = ""
    checkpoints_ok: int = 0
    root: str = ""
    details: list[str] = field(default_factory=list)

    def summary(self) -> str:
        if self.ok:
            return f"LEDGER OK: {self.entries} entries, {self.checkpoints_ok} signed checkpoint(s) verified, root {self.root[:16]}…"
        return f"LEDGER BROKEN at entry {self.first_bad_index}: {self.reason}"


def verify(ledger_lines: list[str], pub_hex: str, witness: dict | None = None) -> Result:
    pub = bytes.fromhex(pub_hex)
    entries: list[dict] = []
    for n, line in enumerate(l for l in ledger_lines if l.strip()):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            return Result(False, len(entries), n, "line is not valid JSON")
        entries.append(e)
    leaves: list[bytes] = []
    cps = 0
    prev = ZERO
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            return Result(False, len(entries), i, "line is valid JSON but not a ledger entry")
        try:
            return_early = _check_entry(e, i, prev, entries, leaves, pub)
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as exc:
            return Result(False, len(entries), i, f"entry is malformed ({type(exc).__name__}: {exc})")
        if isinstance(return_early, Result):
            return return_early
        cps += return_early
        leaves.append(bytes.fromhex(e["hash"]))
        prev = e["hash"]
    return _finish(entries, leaves, cps, witness)


def _check_entry(e, i, prev, entries, leaves, pub):
    """Checks one entry; returns 1 if it was a valid checkpoint, 0 otherwise, or a failing Result."""
    if e.get("index") != i:
        return Result(False, len(entries), i, f"index is {e.get('index')!r}, expected {i} (an entry was removed, added or reordered before this point)")
    if e.get("prev_hash") != prev:
        return Result(False, len(entries), i, "prev_hash does not match the previous entry (the entry before this one was changed or removed)")
    if entry_hash(e) != e.get("hash"):
        return Result(False, len(entries), i, "the entry's content does not match its hash (this entry was edited)")
    if e["type"] == "checkpoint":
        b = e["body"]
        ok, why, size, root = check_signed_note(b["note"], pub)
        if not ok:
            return Result(False, len(entries), i, f"checkpoint: {why}")
        if size != b["size"] or root != b["root"] or size > len(leaves):
            return Result(False, len(entries), i, "checkpoint body disagrees with its signed note")
        if merkle_root(leaves[:size]).hex() != root:
            return Result(False, len(entries), i, f"the signed checkpoint covers {size} entries but they no longer hash to the signed root")
        return 1
    return 0


def _finish(entries, leaves, cps, witness):
    root = merkle_root(leaves).hex()
    if witness:
        wh = witness["hashes"]
        for i, h in enumerate(wh):
            if i >= len(entries):
                return Result(False, len(entries), len(entries), f"truncated: the witness saw {len(wh)} entries but only {len(entries)} remain")
            if entries[i]["hash"] != h:
                return Result(False, len(entries), i, "differs from what the witness recorded earlier (the entry and everything after it was rewritten)")
    return Result(True, len(entries), None, "", cps, root)


def make_witness(ledger_lines: list[str]) -> dict:
    """What the Mac keeps after a successful verification: entry hashes and the size."""
    hs = [json.loads(l)["hash"] for l in ledger_lines if l.strip()]
    return {"size": len(hs), "hashes": hs}


def verify_files(ledger_path: str | Path, pub_hex: str, witness_path: str | Path | None = None, update_witness: bool = False) -> Result:
    lines = Path(ledger_path).read_text().splitlines()
    wp = Path(witness_path) if witness_path else None
    witness = json.loads(wp.read_text()) if wp and wp.exists() else None
    r = verify(lines, pub_hex, witness)
    if r.ok and wp and update_witness:
        wp.write_text(json.dumps(make_witness(lines)))
    return r
