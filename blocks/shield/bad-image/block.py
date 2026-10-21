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


def classify(journal: str) -> tuple[str, str]:
    """Outcome from the update manager's journal lines of ONE upload: ('refused'|'accepted'|'unknown', reason)."""
    if "Signature Validation failed" in journal or "Signature validation failed" in journal:
        return "refused", "the signature check failed and the image was not activated"
    if "error occurred during untar" in journal or "tar failed" in journal:
        return "refused", "the package could not be unpacked"
    if "error when reading the Manifest" in journal or "Unable to read version from manifest" in journal:
        return "refused", "the manifest could not be read"
    if "image ready; need reboot" in journal:
        return "accepted", "the image was staged ('BMC image ready; need reboot to get activated')"
    return "unknown", "no decisive line in the update manager's journal"


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        before = await members(b)
        since = None
        if getattr(b, "conn", None) is not None:
            code, out = await b.ssh("date +%s"); since = int(out.strip()) if out.strip().isdigit() else None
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
        jtext, jout, aborted = "", ("unknown", ""), False
        if since is not None:
            await asyncio.sleep(3)
            code, jtext = await b.ssh(f"journalctl --no-pager --since @{since} 2>&1 | grep -i 'phosphor-software-manager\\|Software.Manager\\|bmcweb' | cut -c1-300")
            jout = classify(jtext); aborted = "ABRT" in jtext or "corrupted size" in jtext
        if jout[0] != "unknown":
            outcome, reason = jout
            if found: reason += f"; firmware entry {sorted(added)[0]} " + ("appeared" if found else "")
            if status >= 300: reason += f"; upload answered HTTP {status}"
        elif status >= 300:
            outcome, reason = "refused", f"upload answered HTTP {status} (the package could not be processed)"
        elif not added:
            outcome, reason = "refused", "no new firmware entry appeared: the package was dropped"
        else:
            new = sorted(added)[0]
            state = await self._activation(b, new)
            outcome = "refused" if state in ("Failed", "Invalid", "None-object") else "accepted"
            reason = f"firmware entry {new} appeared; its activation state is {state}"
        healthy = False
        for _ in range(10):                                      # a restarted update manager needs a few seconds
            await asyncio.sleep(2)
            healthy = (await b.redfish.get("/redfish/v1"))["status"] == 200
            if getattr(b, "conn", None) is not None:
                code, out = await b.ssh("systemctl is-active xyz.openbmc_project.Software.Manager bmcweb")
                healthy = healthy and out.split().count("active") >= 2
            if healthy: break
        if aborted:
            ctx.emit(title_plain="The update manager ABORTED while handling this package (and was restarted)", result="glibc: corrupted size vs. prev_size; SIGABRT", frm="update-service", to="operator", kind="decision",
                     status="fail", ref=f"bad-image:abort:{p['form']}", plain="The BMC's update program crashed on its own memory handling and the system restarted it. Details are kept private until they are reported.",
                     detail_eng="journal: 'corrupted size vs. prev_size', Main process exited, code=dumped, status=6/ABRT (docs/private note, not published)")
        ctx.emit(title_plain=f"The BMC {'ACCEPTED' if outcome == 'accepted' else 'REFUSED'} the {p['form']} package", result=reason,
                 frm="update-service", to="operator", kind="decision", status="ok" if outcome == p["expect"] else "fail", ref=f"bad-image:outcome:{p['form']}",
                 plain=("The package was taken in and would be used at the next restart." if outcome == "accepted" else "The package was not taken in."),
                 detail_eng=f"HTTP {status}; new entries {sorted(added)}; service healthy afterwards: {healthy}")
        return {"http_status": status, "outcome": outcome, "reason": reason, "healthy": healthy, "inventory_added": sorted(added), "manager_aborted": aborted}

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
                Assertion("the BMC stayed healthy", o["healthy"] is True, "Redfish answered and the update service and web server were active (again) within 20 s"),
                Assertion("the update manager did not abort", (not o["manager_aborted"]) or p["allow_manager_abort"], "the update manager aborted and was restarted (private finding)")]
