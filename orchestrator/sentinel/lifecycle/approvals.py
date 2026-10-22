"""approvals.py — host side of two-person hold release: the roster of approvers and their signed approvals ("sentinel.approvers/v1").
Plain English: a safety hold is released only when two different people, in the roles the roster asks for, each sign "I release hold X". The people's private
keys live here, on the Mac (never on the BMC); the BMC knows only their public keys, in a roster signed by the provisioning key. This file makes the test
people and keys, signs the roster, signs approvals, and builds the release request for a hold. Test keys only; real custody (hardware keys, real people,
identity proofing) is an operations matter. Docs: docs/adr/0036-two-person-hold-release.md. Block: core/coordinator-decision."""
from __future__ import annotations
import base64, json, os, re, secrets, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TRUST = ROOT / "bench/.cache/trust"
APPROVERS_DIR = TRUST / "approvers"
DOMAIN = b"sentinel-hold-release/v2\0"
PEOPLE = [("alice", "safety-officer"), ("bob", "operator"), ("carol", "facility-engineer"), ("dave", "security-officer")]
HOLD_ROLES = {"leak-critical": ["safety-officer", "facility-engineer"], "device-untrusted": ["security-officer", "operator"],
              "update-rolled-back": ["operator", "safety-officer"], "default": ["operator", "safety-officer"]}


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _priv(seed: bytes):
    from cryptography.hazmat.primitives.asymmetric import ed25519
    return ed25519.Ed25519PrivateKey.from_private_bytes(seed)


def _pub_hex(seed: bytes) -> str:
    from cryptography.hazmat.primitives import serialization
    return _priv(seed).public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def person_seed(pid: str, directory: Path = APPROVERS_DIR) -> bytes:
    """The secret seed of a test approver (created on first use, mode 0600, on this machine only)."""
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    f = directory / f"{pid}.seed"
    if not f.exists():
        f.write_text(os.urandom(32).hex()); f.chmod(0o600)
    return bytes.fromhex(f.read_text().strip())


def roster_body(people=PEOPLE, holds=HOLD_ROLES, directory: Path = APPROVERS_DIR) -> dict:
    return {"format": "sentinel.approvers/v1", "approvers": [{"id": i, "role": r, "pub": _pub_hex(person_seed(i, directory))} for i, r in people],
            "holds": holds, "key_id": (TRUST / "provisioning.pub").read_text().strip()[:16] if (TRUST / "provisioning.pub").exists() else "test"}


def sign_roster(body: dict, provisioning_seed: bytes | None = None) -> dict:
    seed = provisioning_seed or bytes.fromhex((TRUST / "provisioning.seed").read_text().strip())
    doc = dict(body)
    doc["signature"] = base64.b64encode(_priv(seed).sign(canonical(body))).decode()
    return doc


def approval(hold: str, set_at: int, approver: str, *, nonce: str | None = None, ttl_s: int = 900, now: int | None = None, bmc: str = "", directory: Path = APPROVERS_DIR) -> dict:
    """One approver's signed approval for releasing `hold`, which was set at ledger entry `set_at`."""
    nonce = nonce or secrets.token_hex(16)
    expires = int(time.time() if now is None else now) + ttl_s
    msg = DOMAIN + canonical({"v": 2, "bmc": bmc, "hold": hold, "set_at": set_at, "nonce": nonce, "expires": expires, "approver": approver})
    return {"approver": approver, "nonce": nonce, "expires": expires, "signature": _priv(person_seed(approver, directory)).sign(msg).hex()}


def roles_for(hold: str, holds=HOLD_ROLES) -> list[str]:
    return holds.get(hold) or holds.get(hold.split(":")[0]) or holds["default"]


def approvals_for(hold: str, set_at: int, now: int | None = None, people=PEOPLE, holds=HOLD_ROLES, bmc: str = "", directory: Path = APPROVERS_DIR) -> list[dict]:
    """Two (or as many as the roles need) different people, one per required role, sign. This is what the bench does when a story says 'a named person releases'."""
    chosen, used = [], set()
    for role in roles_for(hold, holds):
        pid = next(i for i, r in people if r == role and i not in used)
        used.add(pid)
        chosen.append(approval(hold, set_at, pid, now=now, bmc=bmc, directory=directory))
    return chosen
