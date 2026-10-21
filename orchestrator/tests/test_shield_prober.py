"""CI gate for the auth-boundary prober: against a mock BMC that follows a route table, the sweep finds nothing; with ONE deliberately
broken route (a privileged route answers a stranger with 200) it must report exactly that route as OPEN. `make shield` runs this."""
import asyncio, base64, json, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentinel.shield import prober, routetable as rt

TABLE = {"routes": [
    {"route": "/redfish/v1/", "methods": ["GET"], "privilege_sets": [["Login"]], "how": "registry:x", "source": "t:1", "websocket": False},
    {"route": "/redfish/v1/Systems/", "methods": ["GET"], "privilege_sets": [["Login"]], "how": "registry:x", "source": "t:2", "websocket": False},
    {"route": "/redfish/v1/Systems/<str>/", "methods": ["GET", "PATCH"], "privilege_sets": [["ConfigureComponents"]], "how": "registry:x", "source": "t:3", "websocket": False},
    {"route": "/redfish/v1/AccountService/Accounts/", "methods": ["GET", "POST"], "privilege_sets": [["ConfigureUsers"]], "how": "registry:x", "source": "t:4", "websocket": False},
    {"route": "/redfish/v1/SessionService/Sessions/", "methods": ["POST"], "privilege_sets": [[]], "how": "override", "source": "t:5", "websocket": False},
    {"route": "/feature/off/", "methods": ["GET"], "privilege_sets": [["Login"]], "how": "registry:x", "source": "t:6", "websocket": False},
]}
USERS = {"root": ("pw", "Administrator"), prober.TEST_USERS["ReadOnly"]: (prober.TEST_PASSWORD, "ReadOnly"), prober.TEST_USERS["Operator"]: (prober.TEST_PASSWORD, "Operator")}


def make_server(broken_route=None):
    def match(path):
        for r in TABLE["routes"]:
            pat = "^" + re.sub(r"<[a-z]+>", "[^/]+", r["route"].rstrip("/") or "/") + "/?$"
            if re.match(pat, path):
                return r

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def handle_any(self):
            path = self.path.split("?")[0]
            n = int(self.headers.get("Content-Length") or 0); self.rfile.read(n)
            if path.startswith("/redfish/v1/AccountService/Accounts") and self.command in ("POST", "DELETE") and self._ident() == "Administrator":
                return self._send(201 if self.command == "POST" else 200)
            row = match(path)
            ident = self._ident()
            if row is not None and row["route"] == broken_route and ident == "Anonymous":
                return self._send(200)                                # the deliberate hole
            if ident == "Anonymous" and not rt.anonymous_ok(path, self.command):
                return self._send(401)                                # like bmcweb: authentication happens before routing
            if row is None or path.startswith("/feature"):
                return self._send(404)
            exp = rt.expected(row, self.command, ident)
            if row["route"] == broken_route and ident == "Anonymous":
                return self._send(200)                                  # the deliberate hole
            if exp == "allow":
                return self._send(200)
            return self._send(401 if ident == "Anonymous" else 403)
        def _ident(self):
            a = self.headers.get("Authorization", "")
            if a.startswith("Basic "):
                u, _, p = base64.b64decode(a[6:]).decode().partition(":")
                if u in USERS and USERS[u][0] == p: return USERS[u][1]
            return "Anonymous"
        def _send(self, code):
            self.send_response(code); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"{}")
        do_GET = do_POST = do_PATCH = do_DELETE = do_PUT = do_HEAD = handle_any
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def run(broken=None):
    srv = make_server(broken)
    try:
        return asyncio.run(prober.sweep(f"http://127.0.0.1:{srv.server_address[1]}", "root", "pw", TABLE))
    finally:
        srv.shutdown()


def test_clean_mock_has_no_findings_and_counts_are_sane():
    rep = run()
    assert rep.findings == [], prober.format_report(rep)
    assert rep.checked > 10 and rep.skipped_writes >= 2


def test_one_broken_route_fails_the_gate_and_is_named():
    rep = run(broken="/redfish/v1/Systems/")
    assert len(rep.findings) == 1
    f = rep.findings[0]
    assert (f.route, f.kind, f.identity, f.status) == ("/redfish/v1/Systems/", "OPEN", "Anonymous", 200)
    assert "/redfish/v1/Systems/" in prober.format_report(rep)
