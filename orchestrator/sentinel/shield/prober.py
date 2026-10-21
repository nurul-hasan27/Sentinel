"""prober.py — ask every web page of the BMC as stranger / read-only / operator / admin and compare with what the code promises.
Plain English: the route table says who may open each page. This opens each page as each kind of user and lists every disagreement.
Safe by design: a call that SHOULD be allowed is only made for reading (GET/HEAD); a call that should be refused may be any method
(it is refused before any work is done) and uses a dummy id and an empty or invalid body. Fresh boot, test users only.
Docs: docs/adr/0024-route-prober.md"""
from __future__ import annotations
import asyncio, json, re
from dataclasses import dataclass, field
import httpx
from .routetable import ROLE_PRIVS, expected

IDENTITIES = ["Anonymous", "ReadOnly", "Operator", "Administrator"]
READ = {"GET", "HEAD"}
TEST_USERS = {"ReadOnly": "p06_readonly", "Operator": "p06_operator"}
TEST_PASSWORD = "Pr0be!Test#2026x"


def concrete(route: str) -> str:
    url = re.sub(r"<[a-z]+>", "x", route)
    return url.rstrip("/") or "/"


@dataclass
class Finding:
    route: str; method: str; identity: str; expected: str; status: int; kind: str; source: str; detail: str = ""; known: str = ""


@dataclass
class Report:
    checked: int = 0; skipped_writes: int = 0; absent: int = 0; skipped_ws: int = 0; unverified_404: list = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    by_identity: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {"checked": self.checked, "authorized_writes_not_exercised": self.skipped_writes, "routes_absent_in_this_build": self.absent, "denied_calls_answered_404_by_signed_in_users": len(self.unverified_404), "unverified_404": self.unverified_404[:200],
                "websocket_routes_not_probed": self.skipped_ws, "findings": [f.__dict__ for f in self.findings], "by_identity": self.by_identity}


async def create_test_users(admin: httpx.AsyncClient) -> None:
    for role, name in TEST_USERS.items():
        r = await admin.post("/redfish/v1/AccountService/Accounts", json={"UserName": name, "Password": TEST_PASSWORD, "RoleId": role, "Enabled": True})
        if r.status_code not in (200, 201, 202, 204):
            raise RuntimeError(f"could not create test user {name}: HTTP {r.status_code} {r.text[:200]}")


async def delete_test_users(admin: httpx.AsyncClient) -> None:
    for name in TEST_USERS.values():
        await admin.delete(f"/redfish/v1/AccountService/Accounts/{name}")


async def sweep(base: str, admin_user: str, admin_password: str, table: dict, *, concurrency: int = 4, only: str = "", progress=None, known: dict | None = None) -> Report:
    known = known or {}
    rep = Report()
    creds = {"Administrator": (admin_user, admin_password), "ReadOnly": (TEST_USERS["ReadOnly"], TEST_PASSWORD), "Operator": (TEST_USERS["Operator"], TEST_PASSWORD), "Anonymous": None}
    clients = {i: httpx.AsyncClient(base_url=base, verify=False, timeout=60, auth=creds[i]) for i in IDENTITIES}
    # bmcweb answers HEAD with a body on a kept-alive connection, which breaks the next response's framing: HEAD gets a fresh connection each time
    head_clients = {i: httpx.AsyncClient(base_url=base, verify=False, timeout=60, auth=creds[i], limits=httpx.Limits(max_keepalive_connections=0)) for i in IDENTITIES}
    sem = asyncio.Semaphore(concurrency)
    try:
        await create_test_users(clients["Administrator"])
        pairs = []
        for row in table["routes"]:
            if only and only not in row["route"]:
                continue
            if row["websocket"]:
                rep.skipped_ws += 1; continue
            for m in row["methods"]:
                pairs.append((row, m))
        rep.by_identity = {i: {"allowed": 0, "denied": 0, "findings": 0} for i in IDENTITIES}

        async def one(row, method, ident):
            exp = expected(row, method, ident)
            if exp == "allow" and method not in READ:
                rep.skipped_writes += 1; return
            url = concrete(row["route"])
            async with sem:
                kw = {} if method in READ or method == "DELETE" else {"json": {"__sentinel_probe__": True}}
                r = None
                for attempt in range(3):                                   # the emulated BMC sometimes refuses a connection under load: retry, then report
                    try:
                        r = await (head_clients if method == "HEAD" else clients)[ident].request(method, url, **kw); break
                    except httpx.HTTPError as e:
                        err = str(e)[:120]; await asyncio.sleep(2)
                if r is None:
                    rep.findings.append(Finding(row["route"], method, ident, exp, 0, "no-answer", row["source"], err)); return
            rep.checked += 1
            st = r.status_code
            if exp == "deny":
                want = 401 if ident == "Anonymous" else 403
                if st == 404 and ident != "Anonymous":
                    # bmcweb authenticates before it routes: a signed-in user gets 404 when the route is not compiled into this build OR the dummy id does not
                    # exist. Telling the two apart would need the call to be made as an allowed user (writes: not done). Counted, listed, not a finding.
                    rep.unverified_404.append(f"{ident} {method} {row['route']}")
                    if "<" not in row["route"]: rep.absent += 1
                    return
                rep.by_identity[ident]["denied"] += 1
                if st != want:
                    kind = "OPEN" if (200 <= st < 400) else "wrong-status"
                    rep.by_identity[ident]["findings"] += 1
                    rep.findings.append(Finding(row["route"], method, ident, f"deny ({want})", st, kind, row["source"], r.text[:100].replace("\n", " ")))
            else:
                rep.by_identity[ident]["allowed"] += 1
                if st in (401, 403):
                    rep.by_identity[ident]["findings"] += 1
                    rep.findings.append(Finding(row["route"], method, ident, "allow", st, "over-restricted", row["source"], r.text[:100].replace("\n", " ")))
            if progress: progress(rep.checked)

        await asyncio.gather(*[one(row, m, ident) for row, m in pairs for ident in IDENTITIES])
        for f in rep.findings:
            f.known = known.get(f"{f.identity} {f.method} {f.route}", "")
        rep.by_identity["_users"] = "test users p06_readonly / p06_operator created and removed"
    finally:
        try:
            await delete_test_users(clients["Administrator"])
        finally:
            for c in list(clients.values()) + list(head_clients.values()):
                await c.aclose()
    return rep


def format_report(rep: Report) -> str:
    unexpected = [f for f in rep.findings if not f.known]
    lines = [f"routes checked: {rep.checked} requests, {rep.skipped_writes} authorized writes not exercised (safe-methods rule), {rep.absent} routes absent in this build, {rep.skipped_ws} websocket routes not probed",
             f"signed-in refused calls answered 404 (route absent in this build, or dummy id not found; not a finding): {len(rep.unverified_404)}",
             f"findings: {len(unexpected)} unexpected, {len(rep.findings) - len(unexpected)} explained (known)"]
    for f in sorted(rep.findings, key=lambda x: (x.kind != "OPEN", x.route, x.method, x.identity)):
        lines.append(f"  [{f.kind}{' / known' if f.known else ''}] {f.identity} {f.method} {f.route}: expected {f.expected}, got {f.status}  ({f.source}) {f.known or f.detail}")
    return "\n".join(lines)
