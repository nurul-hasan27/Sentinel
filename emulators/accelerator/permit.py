"""permit.py — the activation permit of the emulated accelerator (P07a, reset-path closure; a design demonstration, not a vendor feature).
Plain English: the device switches to a freshly stored firmware only if the BMC's Safety Coordinator has handed it a signed, short-lived,
single-use permit for exactly this start-up. A restart without a permit (someone pulled the reset line, a power cycle, a stray activation command)
still happens, but the device boots the old firmware and keeps the new one waiting. The permit is checked with the Coordinator's public key.
Format v2 (115 bytes): kind(1: 1 activate, 2 rollback) | nonce(8) | issued_at(8, big-endian epoch seconds) | ttl_s(2) | image_sha256(32) | signature(64) over
b"sentinel-permit/v2\\0" + the first 51 bytes. The permit names the exact image (SHA-256 of the image file) that may be started; the device compares it with the image it holds.
It is checked when received AND again at the start-up that uses it (a permit that waited too long is void), and any failed or cancelled transfer discards it. Emulated device we wrote: this shows the orchestration and the refusals, not that real silicon offers it.
Honest limits: the Coordinator's signing key is a file on the BMC that root can read, so root can obtain permits the Coordinator would refuse
(docs/security/threat-model.md T10). Docs: docs/adr/0035-activation-permit.md, docs/security/reset-paths.md."""
from __future__ import annotations
import struct

DOMAIN = b"sentinel-permit/v2\0"
KINDS = {1: "activate", 2: "rollback"}
LENGTH = 1 + 8 + 8 + 2 + 32 + 64
MAX_TTL_S = 900
SKEW_S = 120          # the BMC's clock and the device's may differ a little
KEEP_NONCES = 64


def make(sign, kind: int, nonce: bytes, issued_at: int, ttl_s: int, image_sha256: bytes) -> bytes:
    """Build a permit; `sign` is a function bytes -> 64-byte Ed25519 signature (the Coordinator's key). Used by tests and the bench; the BMC signs in C++."""
    if kind not in KINDS or len(nonce) != 8 or not 1 <= ttl_s <= MAX_TTL_S or len(image_sha256) != 32:
        raise ValueError("bad permit fields")
    head = bytes([kind]) + nonce + struct.pack(">QH", issued_at, ttl_s) + image_sha256
    return head + sign(DOMAIN + head)


def check(pub: bytes, token: bytes, now: float, used_nonces: list[str]) -> tuple[dict | None, str]:
    """Is this token a valid, fresh, unused permit? Returns (fields, "ok") or (None, reason). Reasons: length, kind, ttl, signature, expired, future, replayed."""
    if len(token) != LENGTH:
        return None, "length"
    kind, nonce = token[0], token[1:9]
    issued_at, ttl_s = struct.unpack(">QH", token[9:19])
    if kind not in KINDS:
        return None, "kind"
    if not 1 <= ttl_s <= MAX_TTL_S:
        return None, "ttl"
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric import ed25519
        ed25519.Ed25519PublicKey.from_public_bytes(pub).verify(token[51:], DOMAIN + token[:51])
    except (InvalidSignature, ValueError):
        return None, "signature"
    if issued_at > now + SKEW_S:
        return None, "future"
    if now > issued_at + ttl_s + SKEW_S:
        return None, "expired"
    if nonce.hex() in used_nonces:
        return None, "replayed"
    return {"kind": KINDS[kind], "nonce": nonce.hex(), "issued_at": issued_at, "ttl_s": ttl_s, "image": token[19:51].hex()}, "ok"


def still_good(fields: dict, now: float) -> bool:
    """Is a permit that was accepted earlier still inside its life at this later moment (the start-up that would use it)?"""
    return fields["issued_at"] <= now + SKEW_S and now <= fields["issued_at"] + fields["ttl_s"] + SKEW_S
