"""secrets.py — look inside a finished image (its rootfs tar) for things that should not be there or should not be default.
Plain English: a short list of OpenBMC-specific checks (the factory password, the publicly known 'insecure' signing key, baked host keys,
private keys, the default IPMI key) run over the files of the image. No secret is printed: only where it is and a fingerprint.
Rules are OpenBMC-aware on purpose: generic scanners (gitleaks, trufflehog) do not know these defaults. Docs: docs/adr/0025."""
from __future__ import annotations
import hashlib, re, subprocess, tarfile
from dataclasses import dataclass

from .shacrypt import shacrypt

DEFAULT_PASSWORD = "0penBmc"                                        # documented factory default of OpenBMC images (public)
UPSTREAM_INSECURE_PUBKEY_SHA256 = "a48ae977cf91ad27f3a90c2550a990f9e221c083b000d6e4739a6bedd140daa6"   # DER SHA-256 of the public half of meta-phosphor OpenBMC.priv (a public file)
PRIVKEY = re.compile(rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")
SHADOW_ROOT = re.compile(rb"^root:(\$[0-9a-z]+\$[^:$]*\$[^:]*):(\d*):", re.M)


@dataclass
class Hit:
    rule: str; path: str; severity: str; detail: str; fingerprint: str = ""


def _der_sha256(pem: bytes) -> str:
    der = subprocess.run(["openssl", "pkey", "-pubin", "-outform", "DER"], input=pem, capture_output=True).stdout
    return hashlib.sha256(der).hexdigest() if der else ""


def _crypt_matches(hash_: str, password: str) -> bool:
    parts = hash_.split("$")                                      # ['', '6', salt, hash]
    if len(parts) < 4 or parts[1] not in ("1", "5", "6"):
        return False
    if parts[1] in ("5", "6"):                                    # computed here: macOS's LibreSSL cannot do $5$/$6$ (found when a P07a test failed on the Mac)
        try:
            return shacrypt(password, hash_) == hash_
        except ValueError:
            return False
    r = subprocess.run(["openssl", "passwd", f"-{parts[1]}", "-salt", parts[2], password], capture_output=True, text=True)
    return r.stdout.strip() == hash_


def scan_rootfs(tar_path: str, allow_private_key_paths: tuple = ()) -> list[Hit]:
    hits: list[Hit] = []
    seen_activation = False
    with tarfile.open(tar_path) as tf:
        for m in tf:
            if not m.isfile():
                continue
            path = m.name.lstrip(".")
            if path.startswith("/etc/dropbear/") and "host_key" in path and not path.endswith(".pub") or re.match(r"/etc/ssh/ssh_host_.*_key$", path):
                hits.append(Hit("baked-host-key", path, "high", "an SSH host key is part of the image, so every unit built from it shares one identity"))
                continue
            if path.startswith("/etc/activationdata/") and path.endswith("/publickey"):
                seen_activation = True
                pem = tf.extractfile(m).read()
                fp = _der_sha256(pem)
                if fp == UPSTREAM_INSECURE_PUBKEY_SHA256:
                    hits.append(Hit("signing-key-is-public", path, "high", "the image trusts the upstream 'insecure' firmware signing key; its private half is a public file, so anyone can sign a package this image accepts", fp))
                continue
            if m.size > 8_000_000:
                continue
            data = tf.extractfile(m).read()
            if path == "/etc/shadow":
                sm = SHADOW_ROOT.search(data)
                if sm:
                    h, lastchg = sm.group(1).decode(), sm.group(2).decode()
                    if _crypt_matches(h, DEFAULT_PASSWORD):
                        hits.append(Hit("factory-root-password", path, "info" if lastchg == "0" else "high", f"root's password is the documented OpenBMC factory default; last-change field {lastchg or 'empty'} "
                                        + ("(0 = must be changed at first login)" if lastchg == "0" else "(not forced to change)"), hashlib.sha256(h.encode()).hexdigest()[:16]))
                continue
            if PRIVKEY.search(data) and not data.startswith(b"\x7fELF") and path not in allow_private_key_paths:      # programs that merely contain the marker text are not keys
                hits.append(Hit("private-key-in-image", path, "high", "a private key block is stored in the image", hashlib.sha256(data).hexdigest()[:16]))
            if path.endswith(("/netipmid", "/phosphor-net-ipmid")) or path.rsplit("/", 1)[-1] == "netipmid":
                if DEFAULT_PASSWORD.encode() in data:
                    hits.append(Hit("ipmi-default-key-constant", path, "high",
                                    "the IPMI-over-LAN daemon contains the constant '0penBmc' (CVE-2026-16141 describes it as the initial RAKP user key); present, not exploited here", hashlib.sha256(data).hexdigest()[:16]))
    if not seen_activation:
        hits.append(Hit("no-image-signing-key", "/etc/activationdata/", "high", "no image signing public key is installed: firmware package signatures cannot be checked"))
    return hits


def format_hits(hits: list[Hit]) -> str:
    return "\n".join(f"  [{h.severity}] {h.rule}: {h.path} - {h.detail}" + (f" (fingerprint {h.fingerprint})" if h.fingerprint else "") for h in hits) or "  (nothing found)"
