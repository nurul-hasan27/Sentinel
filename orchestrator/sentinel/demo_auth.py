"""demo_auth.py — login and a read-only role for the hosted live demo (make demo-server-up).
Plain English: puts a username/password prompt in front of the console. A "viewer" can only look
and replay saved runs; only an "operator" can start a live run or save a story. Off unless
SENTINEL_DEMO_USERS names a users file, so normal local use is unchanged.
Links: docs/DEMO-LIVE-SERVER.md, scripts/demo-server/make-user.py (writes the users file)."""
from __future__ import annotations
import base64, hashlib, hmac, os, re, time
from pathlib import Path

# What a read-only "viewer" may do: look at everything, replay saved runs, re-run the ledger check (it only reads).
VIEWER_GET = re.compile(r"^/(?!api/runs/[^/]+/raw/)")          # every page and /api GET except the raw probe-record drawer
VIEWER_POST = re.compile(r"^/api/runs/[A-Za-z0-9._-]+/ledger/verify$")
VIEWER_WS = re.compile(r"^/ws/replay/")


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${h.hex()}"


def check_password(password: str, stored: str) -> bool:
    try:
        _, salt, want = stored.split("$")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32)
        return hmac.compare_digest(got.hex(), want)
    except ValueError:
        return False


def load_users(path: Path) -> dict[str, tuple[str, str]]:
    """File lines: name:role:scrypt$salt$hash  (role is viewer or operator). Blank lines and # comments are skipped."""
    users = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"): continue
        name, role, stored = line.split(":", 2)
        if role not in ("viewer", "operator"): raise ValueError(f"bad role for {name}: {role}")
        users[name] = (role, stored)
    if not users: raise ValueError("users file is empty")
    return users


class DemoAuth:
    """ASGI middleware. HTTP Basic login (browsers also send it on the WebSocket upgrade of the same page)."""
    def __init__(self, app, users: dict[str, tuple[str, str]], max_fail: int = 5, lock_s: int = 60):
        self.app, self.users, self.max_fail, self.lock_s = app, users, max_fail, lock_s
        self.fails: dict[str, tuple[int, float]] = {}

    @staticmethod
    def _client(scope) -> str:
        """The caller's address. Behind our own local proxy (Caddy, or an SSH tunnel) every peer is 127.0.0.1, so for a loopback peer
        the last X-Forwarded-For entry (added by that trusted proxy) is used; from anyone else the header is ignored."""
        peer = (scope.get("client") or ("?", 0))[0]
        if peer in ("127.0.0.1", "::1"):
            xff = dict(scope["headers"]).get(b"x-forwarded-for", b"").decode().split(",")[-1].strip()
            if xff: return xff
        return peer

    def _who(self, scope) -> tuple[str | None, bool]:
        """(role or None, locked_out). Tries are counted per (address, user name), so one person's wrong tries cannot lock out another."""
        hdr = dict(scope["headers"]).get(b"authorization", b"").decode()
        name, pw = "", ""
        if hdr.lower().startswith("basic "):
            try: name, _, pw = base64.b64decode(hdr[6:]).decode().partition(":")
            except Exception: name, pw = "", ""
        key = f"{self._client(scope)}|{name}"
        n, until = self.fails.get(key, (0, 0.0))
        if n >= self.max_fail and time.time() < until: return None, True
        if hdr:
            role, stored = self.users.get(name, (None, "scrypt$00$00"))
            ok = check_password(pw, stored)                      # always hashed, so unknown names cost the same time
            if ok and role:
                self.fails.pop(key, None); return role, False
            self.fails[key] = (n + 1, time.time() + self.lock_s)
        return None, False

    async def __call__(self, scope, receive, send):
        if scope["type"] not in ("http", "websocket") or scope.get("path") == "/api/health":
            return await self.app(scope, receive, send)
        role, locked = self._who(scope)
        path = scope["path"]
        if scope["type"] == "websocket":
            allowed = role == "operator" or (role == "viewer" and VIEWER_WS.match(path))
            if not allowed:
                await receive(); await send({"type": "websocket.close", "code": 1008}); return
            return await self.app(scope, receive, send)
        if role is None:
            return await self._deny(send, 429 if locked else 401, "Too many wrong tries, wait a minute." if locked else "Login needed.")
        method = scope["method"]
        if role == "viewer":
            ok = (method in ("GET", "HEAD") and VIEWER_GET.match(path)) or (method == "POST" and VIEWER_POST.match(path))
            if not ok: return await self._deny(send, 403, "Read-only account: this action is switched off.", auth=False)
        return await self.app(scope, receive, send)

    @staticmethod
    async def _deny(send, status: int, text: str, auth: bool = True):
        headers = [(b"content-type", b"text/plain; charset=utf-8")]
        if auth and status == 401: headers.append((b"www-authenticate", b'Basic realm="Sentinel demo (emulated, not real hardware)"'))
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": text.encode()})
