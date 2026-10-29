"""lifecycle/activate — pass 2 of a staged update: the BMC resets the device if the Coordinator allows. Plain English: flip the switch, if the duty manager agrees.
README: blocks/lifecycle/activate/README.md"""
import asyncio, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b)
        before = acc.banks.version; n = len(acc.fw_events)
        b._lc_mark = await C.ledger_size(b)   # the attestation and the confirmation that count come after this point (a BMC reboot between stage and activate adds an older attestation)
        ctx.emit(title_plain="The operator asks the BMC to activate the staged firmware", result="sentinel-device-reset", frm="operator", to="update-gate", kind="send", ref="activate:ask",
                 plain="Pass two of a staged update: the new firmware is already in the spare bank; making it run needs a device reset, and the BMC will only do that if the Coordinator says so.")
        code, out = await b.ssh("sentinel-device-reset; echo EXIT=$?")
        exit_code = int(out.strip().rsplit("EXIT=", 1)[-1] or 1) if "EXIT=" in out else code
        done = None
        if exit_code == 0:
            t0 = time.monotonic()
            while time.monotonic() - t0 < p["wait_s"]:
                if any(e["kind"] == "ready" for e in acc.fw_events[n:]):
                    done = next(e for e in acc.fw_events[n:] if e["kind"] == "ready"); break
                await asyncio.sleep(0.5)
        dev = acc.fw_events[n:]
        reboot = next((e for e in dev if e["kind"] == "reboot"), None)
        return {"exit_code": exit_code, "reset": exit_code == 0 and done is not None, "version_before": before, "version_after": acc.banks.version,
                "dark_s": done.get("dark_measured_s") if done else None, "device_events": [e["kind"] for e in dev], "rebooted_to": reboot["to"] if reboot else None}

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["expect"] == "refused":
            return [Assertion("the BMC refused to reset the device", o["exit_code"] == 3, f"exit code {o['exit_code']}"),
                    Assertion("the device kept running the old firmware", o["version_after"] == o["version_before"] and "reboot" not in o["device_events"], f"events {o['device_events']}")]
        if p["expect"] == "stays":
            return [Assertion("the BMC reset the device", o["reset"], f"exit code {o['exit_code']}, device events {o['device_events']}"),
                    Assertion("the device came back on the same firmware (the damaged spare image was ignored)", o["version_after"] == o["version_before"] and "refused" in o["device_events"], f"{o['version_before']} -> {o['version_after']}; events {o['device_events']}")]
        if p["expect"] == "heals":
            return [Assertion("the BMC reset the device", o["reset"], f"exit code {o['exit_code']}, device events {o['device_events']}"),
                    Assertion("the device repaired itself by starting the other bank", "healed" in o["device_events"] and o["version_after"] != o["version_before"], f"{o['version_before']} -> {o['version_after']}; events {o['device_events']}")]
        return [Assertion("the BMC reset the device", o["reset"], f"exit code {o['exit_code']}, device events {o['device_events']}"),
                Assertion("the device runs a different firmware now", o["version_after"] != o["version_before"], f"{o['version_before']} -> {o['version_after']}")]
