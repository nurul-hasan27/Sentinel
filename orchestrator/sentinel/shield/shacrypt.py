"""shacrypt.py — SHA-256 / SHA-512 password hashing in the "crypt" format ($5$ and $6$), in plain Python.
Plain English: the check "is the factory password still the one in this image?" needs to recompute a Linux password hash. macOS ships LibreSSL, whose `openssl passwd`
cannot do $5$/$6$, and Python 3.13+ no longer has `crypt`, so the public algorithm (Ulrich Drepper, "Unix crypt using SHA-256 and SHA-512", 2016 spec) is written out here.
Checked against the specification's own test vectors in orchestrator/tests/test_shacrypt.py. Not used to create passwords for any real system."""
from __future__ import annotations
import hashlib

_B64 = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_ORDER512 = [(0, 21, 42), (22, 43, 1), (44, 2, 23), (3, 24, 45), (25, 46, 4), (47, 5, 26), (6, 27, 48), (28, 49, 7), (50, 8, 29), (9, 30, 51), (31, 52, 10),
             (53, 11, 32), (12, 33, 54), (34, 55, 13), (56, 14, 35), (15, 36, 57), (37, 58, 16), (59, 17, 38), (18, 39, 60), (40, 61, 19), (62, 20, 41)]
_ORDER256 = [(0, 10, 20), (21, 1, 11), (12, 22, 2), (3, 13, 23), (24, 4, 14), (15, 25, 5), (6, 16, 26), (27, 7, 17), (18, 28, 8), (9, 19, 29)]


def _b64(b2: int, b1: int, b0: int, n: int) -> str:
    w = (b2 << 16) | (b1 << 8) | b0
    out = ""
    for _ in range(n):
        out += _B64[w & 0x3F]; w >>= 6
    return out


def _digest(prefix: str, password: bytes, salt: bytes, rounds: int) -> str:
    h = hashlib.sha512 if prefix == "6" else hashlib.sha256
    size = 64 if prefix == "6" else 32
    a = h(password + salt)
    b = h(password + salt + password).digest()
    n = len(password)
    while n > size: a.update(b); n -= size
    a.update(b[:n])
    n = len(password)
    while n > 0:
        a.update(b if n & 1 else password); n >>= 1
    ad = a.digest()
    dp = h(password * len(password)).digest()
    p = (dp * (len(password) // size + 1))[:len(password)]
    ds = h(salt * (16 + ad[0])).digest()
    s = (ds * (len(salt) // size + 1))[:len(salt)]
    for i in range(rounds):
        c = h()
        c.update(p if i & 1 else ad)
        if i % 3: c.update(s)
        if i % 7: c.update(p)
        c.update(ad if i & 1 else p)
        ad = c.digest()
    out = ""
    if prefix == "6":
        for x, y, z in _ORDER512: out += _b64(ad[x], ad[y], ad[z], 4)
        out += _b64(0, 0, ad[63], 2)
    else:
        for x, y, z in _ORDER256: out += _b64(ad[x], ad[y], ad[z], 4)
        out += _b64(0, ad[31], ad[30], 3)
    return out


def shacrypt(password: str, setting: str) -> str:
    """setting like '$6$salt' or '$5$rounds=10000$salt' (a full hash is accepted: everything after the salt is ignored). Returns the full crypt string."""
    parts = setting.split("$")
    if len(parts) < 3 or parts[0] != "" or parts[1] not in ("5", "6"):
        raise ValueError("only $5$ and $6$ settings are supported")
    prefix, rest, rounds, explicit = parts[1], parts[2:], 5000, False
    if rest[0].startswith("rounds="):
        rounds, explicit = max(1000, min(999999999, int(rest[0][7:]))), True
        rest = rest[1:]
    salt = rest[0].encode()[:16]
    head = f"${prefix}$" + (f"rounds={rounds}$" if explicit else "") + salt.decode()
    return head + "$" + _digest(prefix, password.encode(), salt, rounds)
