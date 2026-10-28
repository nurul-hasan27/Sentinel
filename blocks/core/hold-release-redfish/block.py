"""core/hold-release-redfish — release a hold as logged-in users. Plain English: two staff badges at the vault.
README: blocks/core/hold-release-redfish/README.md"""
import re
import httpx
from sentinel.sdk import Assertion, Block

USERS = {"alice": ("Operator", "Sentinel#Alice1"), "bob": ("Administrator", "Sentinel#Bobby2"), "carol": ("ReadOnly", "Sentinel#Carol3")}
COORD = "busctl call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"
ACTION = "/redfish/v1/Managers/bmc/Actions/Oem/Sentinel.ReleaseHold/"


def parse_dbus(out: str):
    """busctl reply '(bssta s) true "ok" "text" 12 2 "alice" "bob"' -> (released, reason, detail, users)."""
    m = re.match(r'^\S+\s+(true|false)\s+"((?:[^"\\]|\\.)*)"\s+"((?:[^"\\]|\\.)*)"\s+(\d+)\s+(\d+)((?:\s+"[^"]*")*)', out.strip())
    if not m: return None
    return m.group(1) == "true", m.group(2), m.group(3), re.findall(r'"([^"]*)"', m.group(6))


class Impl(Block):
    def client(self, b, user=None):
        base = dict(base_url=str(b.redfish.client.base_url), verify=False, timeout=30)
        if user: base["auth"] = (user, USERS[user][1])
        else: base["auth"] = b.redfish.client.auth
        return httpx.AsyncClient(**base)

    async def run(self, ctx, p):
        b = ctx.bench; a = p["action"]
        out = {"action": a, "user": p["user"], "http": None, "released": None, "reason": "", "approved_by": [], "users_created": []}
        if a == "create-users":
            async with self.client(b) as c:
                for name, (role, pw) in USERS.items():
                    r = await c.post("/redfish/v1/AccountService/Accounts", json={"UserName": name, "Password": pw, "RoleId": role})
                    if r.status_code not in (200, 201): raise RuntimeError(f"could not create {name}: HTTP {r.status_code} {r.text[:150]}")
                    out["users_created"].append(f"{name}:{role}")
            ctx.emit(title_plain="Three accounts created on the BMC", result=", ".join(out["users_created"]), frm="operator", to="bmcweb", kind="send", ref="accounts",
                     plain="An Operator, an Administrator and a read-only user are created through the BMC's account service.")
            return out
        if a == "approve":
            async with self.client(b, p["user"]) as c:
                r = await c.post(ACTION, json={"Hold": p["hold"]})
            out["http"] = r.status_code
            if r.status_code == 200:
                j = r.json(); out.update(released=j.get("Released"), reason=j.get("Reason", ""), approved_by=j.get("ApprovedBy", []))
            ctx.emit(title_plain=f"{p['user']} ({USERS[p['user']][0]}) asked to release '{p['hold']}'", result=f"HTTP {r.status_code}; " + (f"{out['reason']}" if r.status_code == 200 else "refused by the web service"),
                     frm="operator", to="bmcweb", kind="send", ref=f"release:{p['user']}", plain="A logged-in person asks the BMC to release the hold. The BMC knows who it is from the login, not from the request.")
            return out
        code, txt = await b.ssh(f"{COORD} ApproveHoldRelease sss {p['hold']} mallory Administrator 2>&1")
        d = parse_dbus(txt)
        out["http"] = code
        if d: out.update(released=d[0], reason=d[1], approved_by=d[3])
        ctx.emit(title_plain="Someone with a root shell on the BMC called the Coordinator directly, naming an Administrator", result=(out["reason"] or txt.strip()[:80]), frm="operator", to="coord", kind="send",
                 ref="release:direct", plain="Even as root, a call that does not come from the web service is refused, whatever name it claims.")
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["action"] == "create-users": return [Assertion("three accounts exist", len(o["users_created"]) == 3)]
        if p["action"] == "approve":
            a.append(Assertion(f"the web service answered HTTP {p['expect_http']}", o["http"] == p["expect_http"], f"HTTP {o['http']}"))
            if p["expect_http"] == 200:
                a.append(Assertion("released" if p["expect_released"] else "not released yet", bool(o["released"]) == p["expect_released"], f"reason {o['reason']}"))
                if p["expect_reason"]: a.append(Assertion(f"reason is {p['expect_reason']}", o["reason"] == p["expect_reason"], f"reason {o['reason']}"))
            return a
        return [Assertion("a direct caller is refused", o["released"] is False and o["reason"] == (p["expect_reason"] or "caller-not-bmcweb"), f"{o['reason'] or 'no reply'}")]
