"""lifecycle/stage-update — hand a firmware package to the BMC and see what it does. Plain English: deliver the new medicine.
README: blocks/lifecycle/stage-update/README.md"""
import hashlib, json, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C, packages as P


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b)
        prev_version = acc.banks.version
        new = P.make(p["version"], p["form"], staged=p["staged"], force=p["force"], payload_kib=p["payload_kib"], method=(p.get("activation") or None))
        old = P.make(prev_version, "good", force=True)          # the package that puts the running firmware back (forced: it is older)
        apply = "OnReset" if p["staged"] else "Immediate"
        ctx.emit(title_plain=f"The operator hands firmware {p['version']} to the BMC" + (" (staged: it will wait for a reset)" if p["staged"] else ""),
                 result=f"{len(new.data)} bytes, sha256 {new.sha256[:12]}", frm="operator", to="package-store", kind="send", ref=f"stage-update:package:{new.sha256[:12]}",
                 plain="A signed-by-us test package is copied to the BMC. A copy of the package that restores the current firmware is stored next to it, in case the new one has to be undone.",
                 detail_eng=f"package form {p['form']}, staged={p['staged']}, apply time {apply}; rollback package for {prev_version} (force flag set), sha256 {old.sha256[:12]}")
        # the release signer lists what may be installed: the new package and the way back (the package that restores the running firmware)
        data_new = new.data
        img_sha = lambda pkg: hashlib.sha256(pkg.image).hexdigest()          # the component image inside the package: the activation permit is bound to it
        entries = [{"version": p["version"], "sha256": new.sha256, "image_sha256": img_sha(new)}, {"version": prev_version, "sha256": old.sha256, "image_sha256": img_sha(old), "rollback_of": p["version"]}]
        if p["release"] == "modified-package":                       # the file on the BMC is not the file the signer signed
            tampered = bytearray(new.data); tampered[len(tampered) // 2] ^= 0x01; data_new = bytes(tampered)
        pub = await C.publish_release(b, entries, p["release"])
        ctx.emit(title_plain=f"The release signer publishes the list of installable packages ({p['release']})", result=f"{len(entries)} entries, signed={pub.get('signed')}", frm="release-signer", to="package-store", kind="send",
                 ref="stage-update:release-list", plain="Before anything is sent to the device, the BMC checks that this exact file is on a list signed by the release signer. Here the signer publishes that list" + (" (but in a wrong form, to prove the check works)." if p["release"] != "signed" else "."),
                 detail_eng=f"release form {p['release']}: {json.dumps(pub, default=str)[:300]}")
        await C.store_packages(b, {"incoming.pldm": data_new, "incoming.version": p["version"].encode(), "rollback.pldm": old.data, "rollback.version": prev_version.encode()})
        start = await C.ledger_size(b); b._lc_mark = start; n_dev = b._lc_dev_mark = len(acc.fw_events); t0 = time.monotonic()
        code, out = await b.ssh(f". /usr/lib/sentinel/lifecycle.sh; start_update {C.STORE}/incoming.pldm {apply}")
        if code != 0:
            raise RuntimeError(f"the update agent did not accept the package: {out.strip()[:300]}")
        ctx.emit(title_plain="The BMC's update agent has the package", result=out.strip()[:120], frm="operator", to="pldm-fwupdate", kind="send", ref="stage-update:StartUpdate",
                 plain="The update agent (pldmd) accepted the package and will now run its before-the-update check, then send the firmware.",
                 detail_eng="busctl call xyz.openbmc_project.PLDM <component> xyz.openbmc_project.Software.Update StartUpdate hs <fd> ApplyTime." + apply)
        res, mine = await C.wait_for(b, start, lambda es: C.outcome_from(es), p["wait_s"])
        dev = acc.fw_events[n_dev:]
        started = next((e["t"] for e in dev if e["kind"] == "update-start"), None)
        staged_t = next((e["t"] for e in dev if e["kind"] == "staged"), None)
        return {"outcome": res or "timeout", "package": {"version": p["version"], "form": p["form"], "bytes": len(new.data), "sha256": new.sha256, "staged": p["staged"]},
                "rollback_package": {"version": prev_version, "sha256": old.sha256}, "previous_version": prev_version, "apply_time": apply,
                "transfer_s": round(staged_t - started, 2) if started and staged_t else None, "device_events": [e["kind"] for e in dev],
                "ledger_indexes": [e["index"] for e in mine if e["type"].startswith("update_") or e["type"] == "decision"], "wall_s": round(time.monotonic() - t0, 1)}

    async def verify(self, ctx, p):
        o = ctx.outputs; a = []
        if p["expect_outcome"]:
            a.append(Assertion(f"update outcome is {p['expect_outcome']}", o["outcome"] == p["expect_outcome"], f"got {o['outcome']!r}; ledger entries {o['ledger_indexes']}; device events {o['device_events']}"))
        if o["outcome"] in ("activated", "staged"):
            a.append(Assertion("the device received and verified the image", "update-start" in o["device_events"] and "staged" in o["device_events"], f"device events: {o['device_events']}"))
        if o["outcome"] in ("refused_gate", "refused_release"):
            a.append(Assertion("not a single byte of firmware reached the device", "update-start" not in o["device_events"], f"device events: {o['device_events']}"))
        return a
