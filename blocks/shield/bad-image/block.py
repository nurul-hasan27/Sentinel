"""shield/bad-image — offer the BMC a damaged or untrusted firmware package. Plain English: hand the guard a torn, tampered or wrongly stamped parcel.
README: blocks/shield/bad-image/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block
from sentinel.shield import packages

UPLOAD = "/redfish/v1/UpdateService/update-multipart"
INVENTORY = "/redfish/v1/UpdateService/FirmwareInventory"


async def members(b) -> set:
    r = await b.redfish.get(INVENTORY)
    return {m["@odata.id"].rsplit("/", 1)[-1] for m in r["body"].get("Members", [])}


async def find_by_version(b, marker: str):
    """The entry our package created is the one whose Version is the marker we put in its manifest (the inventory also lists the running image)."""
    for vid in sorted(await members(b)):
        r = await b.redfish.get(f"{INVENTORY}/{vid}")
        if r["status"] == 200 and r["body"].get("Version") == marker:
            return vid
    return None


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        before = await members(b)
        marker = f"sentinel-{p['form']}-{int(time.time())}"
        data = packages.build(p["form"], version=marker)
        ctx.emit(title_plain=f"Offering a {p['form']} package ({packages.describe(p['form'])})", result=f"{len(data)} bytes, staged only (OnReset), never applied",
                 frm="operator", to="update-service", kind="send", ref=f"bad-image:send:{p['form']}",
                 plain="A tiny test package, not real firmware, is handed to the BMC's update service. It is not activated.",
                 detail_eng=f"POST {UPLOAD} Targets=/redfish/v1/Managers/bmc @Redfish.OperationApplyTime=OnReset")
        params = json.dumps({"@Redfish.OperationApplyTime": "OnReset", "Targets": ["/redfish/v1/Managers/bmc"]})
        r = await b.redfish.client.post(UPLOAD, files={"UpdateParameters": (None, params, "application/json"), "UpdateFile": ("pkg.tar", data, "application/octet-stream")})
        status = r.status_code
        b.sink({"probe": "redfish", "ref": f"bad-image:post:{p['form']}", "text": f"POST UpdateService {p['form']} -> {status}", "raw": {"form": p["form"], "status": status, "bytes": len(data)}})
        added, state, reason, found = set(), None, "", None
        t0 = time.monotonic()
        while status < 300 and time.monotonic() - t0 < p["wait_s"]:
            found = await find_by_version(b, marker)
            if found: break
            await asyncio.sleep(1.5)
        if found: added = {found}
        if status >= 300:
            outcome, reason = "refused", f"upload answered HTTP {status} (the package could not be processed)"
        elif not added:
            outcome, reason = "refused", "no new firmware entry appeared: the package was dropped"
        else:
            new = sorted(added)[0]
            state = await self._activation(b, new)
            outcome = "refused" if state in ("Failed", "Invalid", "None-object") else "accepted"
            reason = f"firmware entry {new} appeared; its activation state is {state}"
        await asyncio.sleep(3)
        healthy = (await b.redfish.get("/redfish/v1"))["status"] == 200
        if getattr(b, "conn", None) is not None:
            code, out = await b.ssh("systemctl is-active xyz.openbmc_project.Software.Manager bmcweb")
            healthy = healthy and out.split().count("active") >= 2
        ctx.emit(title_plain=f"The BMC {'ACCEPTED' if outcome == 'accepted' else 'REFUSED'} the {p['form']} package", result=reason,
                 frm="update-service", to="operator", kind="decision", status="ok" if outcome == p["expect"] else "fail", ref=f"bad-image:outcome:{p['form']}",
                 plain=("The package was taken in and would be used at the next restart." if outcome == "accepted" else "The package was not taken in."),
                 detail_eng=f"HTTP {status}; new entries {sorted(added)}; service healthy afterwards: {healthy}")
        return {"http_status": status, "outcome": outcome, "reason": reason, "healthy": healthy, "inventory_added": sorted(added)}

    async def _activation(self, b, vid: str) -> str:
        if getattr(b, "conn", None) is None:
            r = await b.redfish.get(f"{INVENTORY}/{vid}")
            return "Active" if r["status"] == 200 and r["body"].get("Status", {}).get("Health") == "OK" else "Failed"
        for _ in range(8):                                      # the Activation interface appears a moment after the entry; a failed one settles on Failed
            code, out = await b.ssh(f"busctl get-property xyz.openbmc_project.Software.Manager /xyz/openbmc_project/software/{vid} xyz.openbmc_project.Software.Activation Activation 2>&1")
            if code == 0 and "Unknown object" not in out:
                state = out.strip().rsplit(".", 1)[-1].strip('"')
                if state not in ("NotReady", "Activating"):
                    return state
            await asyncio.sleep(1.5)
        return "None-object"

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion(f"the package was {p['expect']}", o["outcome"] == p["expect"], o["reason"]),
                Assertion("the BMC stayed healthy", o["healthy"] is True, "Redfish answered and the update service and web server were active")]
