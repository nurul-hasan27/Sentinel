"""trust/component-integrity-in-redfish — the device in the standard Redfish register. Plain English: look in the visitor register."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        r = await b.redfish.get("/redfish/v1/ComponentIntegrity")
        out = {"available": r["status"] == 200, "members": [], "statuses": []}
        if out["available"]:
            for m in r["body"].get("Members", []):
                uri = m["@odata.id"]
                d = await b.redfish.get(uri)
                if d["status"] != 200: continue
                body = d["body"]
                st = (((body.get("SPDM") or {}).get("IdentityAuthentication") or {}).get("ResponderAuthentication") or {}).get("VerificationStatus")
                out["members"].append(uri); out["statuses"].append(st)
        found = bool(out["members"])
        b.ssh_event("component-integrity", "ComponentIntegrity in Redfish" if found else "ComponentIntegrity page is empty (prototype)",
                    f"{len(out['members'])} entr{'y' if len(out['members']) == 1 else 'ies'}; status {out['statuses'] or 'n/a'}",
                    plain=("The standard Redfish register lists the device and its identity-check result." if found else
                           "The standard Redfish register has no entry yet: the web part is an unmerged upstream change and needs a link the SPDM daemon does not publish yet."),
                    eng=f"GET /redfish/v1/ComponentIntegrity -> {r['status']}; members {out['members']}", status="ok" if found or not p["require"] else "fail", frm="bmcweb", to="operator",
                    plane="trust", block="trust/component-integrity-in-redfish", probe="redfish", raw=out | {"http": r["status"]})
        return out

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        if p["require"]:
            a.append(Assertion("a ComponentIntegrity entry exists", bool(o["members"]), "the collection is empty or missing"))
        if p["expect_status"]:
            a.append(Assertion("status as expected", p["expect_status"] in [str(s) for s in o["statuses"]], f"statuses: {o['statuses']}"))
        return a
