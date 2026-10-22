"""release.py — host tool for the signed release list ("sentinel.release/v1").
Plain English: the release signer (here: a test key on the Mac) writes down which exact firmware files may be installed, until when, which have been
withdrawn and the lowest allowed version, and signs the list. The BMC refuses any package that is not on a valid list (daemons/sentinel-coordinator
src/release.cpp). This file makes keys, builds and signs lists, and asks the BMC-side checker "would you accept this file?" for tests.
Uses the same canonical JSON as the ledger and the reference-values file. Test keys only; real key custody needs hardware. Docs: docs/adr/0034 (P07a),
docs/security/threat-model.md (T1). Block: blocks/lifecycle/release-check."""
from __future__ import annotations
import base64, hashlib, json, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TRUST = ROOT / "bench/.cache/trust"
CHECKER = ROOT / "bench/.cache/daemons-build/sentinel-coordinator/sentinel-release-tool"
FORMAT = "sentinel.release/v1"


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _key(seed: bytes):
    from cryptography.hazmat.primitives.asymmetric import ed25519
    return ed25519.Ed25519PrivateKey.from_private_bytes(seed)


def pub_hex(seed: bytes) -> str:
    from cryptography.hazmat.primitives import serialization
    return _key(seed).public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def make_keys(directory: Path = TRUST, name: str = "release", force: bool = False) -> tuple[bytes, str]:
    """Creates <name>.seed (secret, mode 0600) and <name>.pub in `directory` unless they exist. The release key is a different key from the provisioning key."""
    import os
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    sf, pf = directory / f"{name}.seed", directory / f"{name}.pub"
    if force or not sf.exists():
        seed = os.urandom(32)
        sf.write_text(seed.hex()); sf.chmod(0o600)
        pf.write_text(pub_hex(seed))
    seed = bytes.fromhex(sf.read_text().strip())
    return seed, pub_hex(seed)


def build(seed: bytes, device_class: str, releases: list[dict], *, min_version: str, issued: int | None = None, valid_s: int = 90 * 24 * 3600,
          revoked: list[str] | None = None, key_id: str | None = None, sign: bool = True) -> dict:
    """releases: [{"version": "1.1.0", "sha256": "<64 hex>", "rollback_of": "1.0.0" (optional)}]."""
    issued = int(time.time()) - 60 if issued is None else issued
    body = {"format": FORMAT, "device_class": device_class, "issued": issued, "expires": issued + valid_s, "min_version": min_version,
            "releases": releases, "revoked": revoked or [], "key_id": key_id or pub_hex(seed)[:16]}
    if sign:
        body["signature"] = base64.b64encode(_key(seed).sign(canonical(body))).decode()
    return body


def write(doc: dict, path: Path) -> Path:
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2))
    return path


def check(manifest: Path, pub: str, device_class: str, package: Path, version: str = "", running: str = "", now: int | None = None,
          checker: Path = CHECKER) -> dict:
    """Runs the BMC-side checker (the same C++ code the Coordinator uses) on this host. Returns {allowed, reason, detail, sha256, list_sha256}."""
    cmd = [str(checker), str(manifest), pub, device_class, str(package), version, running] + ([str(now)] if now is not None else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    parts = r.stdout.strip().split("|")
    out = {"allowed": parts[0] == "allow", "reason": parts[1] if len(parts) > 1 else "?", "detail": parts[2] if len(parts) > 2 else r.stderr.strip(), "exit": r.returncode}
    for p in parts[3:]:
        k, _, v = p.partition("=")
        out["list_sha256" if k == "list" else k] = v
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
