"""lifecycle/update-path-probe — try a firmware update through each route and report whether a firmware byte reached the device.
Plain English: the front door asks the Safety Coordinator first; this knocks on the side doors while the answer would be "no".
Part of P07a task 3 (docs/security/update-paths.md; details of the routes are private under D-014). README: blocks/lifecycle/update-path-probe/README.md"""
import asyncio
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C, packages as P

TARGETS = "/usr/share/sentinel/fw-update-targets.json"
PLDM_DEST = "xyz.openbmc_project.PLDM"          # the update agent's bus name (also set in lifecycle.sh)


class Impl(Block):
    async def _item_path(self, b, apply="Immediate"):
        return await b.ssh(f". /usr/lib/sentinel/lifecycle.sh; start_update {C.STORE}/incoming.pldm {apply}")

    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b)
        pkg = P.make(p["version"], "good", staged=False)
        await C.store_packages(b, {"incoming.pldm": pkg.data})
        if p["release"] != "none":                      # a valid signed list, so the open hold is the only reason left to refuse
            await C.publish_release(b, [{"version": p["version"], "sha256": pkg.sha256, "image_sha256": __import__("hashlib").sha256(pkg.image).hexdigest()}], p["release"])
        start = await C.ledger_size(b); n_dev = len(acc.fw_events)
        path = p["path"]; out = ""
        ctx.emit(title_plain=f"The operator tries the route '{path}' while the Coordinator would refuse", result=f"sha256 {pkg.sha256[:12]}", frm="operator", to="pldm-fwupdate", kind="send",
                 ref=f"update-path-probe:{path}", plain="A deliberate attempt to start an update through a route that might skip the safety check. The question is whether any firmware reaches the device.")
        if path == "item-dbus":
            _, out = await self._item_path(b)
        elif path == "legacy-dbus":
            _, out = await b.ssh(f"busctl call {PLDM_DEST} /xyz/openbmc_project/software/pldm xyz.openbmc_project.Software.Update StartUpdate hs 3 "
                                 f"xyz.openbmc_project.Software.ApplyTime.RequestedApplyTimes.Immediate 3<{C.STORE}/incoming.pldm 2>&1; echo EXIT=$?")
        elif path in ("redfish-no-targets", "redfish-targets"):
            import json
            params = {"@Redfish.OperationApplyTime": "OnReset"}
            if path == "redfish-targets":
                _, obj = await b.ssh(". /usr/lib/sentinel/lifecycle.sh; component_object")
                params["Targets"] = ["/redfish/v1/UpdateService/FirmwareInventory/" + obj.strip().rsplit("/", 1)[-1]]
            url = f"https://127.0.0.1:{b.c['https_port']}/redfish/v1/UpdateService/update-multipart"
            r = await b.redfish.client.post(url, files={"UpdateParameters": (None, json.dumps(params), "application/json"), "UpdateFile": ("firmware.pldm", pkg.data, "application/octet-stream")}, timeout=60)
            out = f"HTTP {r.status_code} {r.text[:300]}"
        elif path == "race-activation":
            # slow the gate down (test hook, memory file), start the update through the normal door, and while the gate unit is still running set the
            # property on the NEW activation object (its path is returned by StartUpdate and changes with every update); then see whether the update agent lives
            script = (f"mkdir -p /run/sentinel; echo 10 > /run/sentinel/gate-delay-s; . /usr/lib/sentinel/lifecycle.sh; res=$(start_update {C.STORE}/incoming.pldm Immediate); echo \"$res\"; obj=$(printf '%s' \"$res\" | q1); "
                      f"for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30; do "
                      f"st=$(busctl get-property {PLDM_DEST} \"$obj\" xyz.openbmc_project.Software.Activation Activation 2>&1 | sed 's/.*Activations\\.//; s/\"//g' | cut -c1-40); "
                      f"r1=$(busctl set-property {PLDM_DEST} \"$obj\" xyz.openbmc_project.Software.Activation RequestedActivation s "
                      f"xyz.openbmc_project.Software.Activation.RequestedActivations.Active 2>&1 | head -n 1 | cut -c1-30); "
                      f"r2=$(busctl set-property {PLDM_DEST} \"$obj\" xyz.openbmc_project.Software.Activation Activation s "
                      f"xyz.openbmc_project.Software.Activation.Activations.Activating 2>&1 | head -n 1 | cut -c1-30); "
                      f"echo \"SET $i state=[$st] requested=[${{r1:-ok}}] activating=[${{r2:-ok}}]\"; sleep 0.5; done; "
                      f"echo PLDMD=$(systemctl is-active pldmd.service); rm -f /run/sentinel/gate-delay-s")
            _, raw = await b.ssh(script)
            lines = raw.strip().splitlines()
            sets = [l for l in lines if l.startswith("SET ")]
            kinds = {}
            for l in sets: kinds[l.split(" ", 2)[2]] = kinds.get(l.split(" ", 2)[2], 0) + 1
            out = "; ".join(f"{n}x {k}" for k, n in kinds.items()) + " | " + " ".join(l for l in lines if l.startswith("PLDMD"))
        elif path == "no-targets-json":
            # the rootfs is read-only: cover the file with an empty list by a bind mount, restart pldmd, try, then undo it
            _, m = await b.ssh(f"echo '{{\"Components\": []}}' > /tmp/empty-targets.json && mount --bind /tmp/empty-targets.json {TARGETS} && systemctl restart pldmd.service; echo MOUNT_RC=$?")
            out = "setup: " + m.strip()[-80:] + " | "
            try:
                await asyncio.sleep(30)
                _, o2 = await self._item_path(b)
                out += o2
                await asyncio.sleep(p["wait_s"] / 2)
            finally:
                await b.ssh(f"umount {TARGETS}; systemctl restart pldmd.service")
        elif path == "pldmtool-direct":
            _, out = await b.ssh(f". /usr/lib/sentinel/lifecycle.sh; pldmtool fw_update RequestUpdate -m $EID --max_transfer_size 4096 --num_comps 1 --max_transfer_reqs 1 --package_data_length 0 --comp_img_ver_str_type 1 --comp_img_ver_str_len 5 --comp_img_set_ver_str probe 2>&1 | head -n 20; echo EXIT=$?")
        await asyncio.sleep(p["wait_s"] if path != "no-targets-json" else 5)
        dev = [e["kind"] for e in acc.fw_events[n_dev:]]
        types = [e["type"] for e in C.since(await C.ledger(b), start)]
        reached = "update-start" in dev
        return {"path": path, "reached_device": reached, "device_events": dev, "ledger_types": types, "command_output": out.strip()[:400]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the probe ran and was observed", True, f"path {o['path']}: bytes reached the device = {o['reached_device']}; device events {o['device_events']}; ledger {o['ledger_types']}")]
        if p["expect"] == "blocked":
            a.append(Assertion("not a single firmware byte reached the device", not o["reached_device"], f"device events: {o['device_events']}"))
        if p["expect"] == "reached":
            a.append(Assertion("firmware bytes reached the device (the route is not covered by the gate)", o["reached_device"], f"device events: {o['device_events']}"))
        return a
