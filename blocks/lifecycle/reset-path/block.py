"""lifecycle/reset-path — restart the device by a route that skips the Safety Coordinator and see whether the stored firmware starts.
Plain English: pull the plug without the duty manager's card. README: blocks/lifecycle/reset-path/README.md"""
import asyncio, time
from sentinel.sdk import Assertion, Block
from sentinel.lifecycle import common as C


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; acc = C.device_of(b)
        before, pend_before, n = acc.banks.version, acc.banks.pending, len(acc.fw_events)
        ctx.emit(title_plain=f"Someone restarts the accelerator without the Coordinator's permit ({p['path']})", result=p["path"], frm="operator", to="fw-device", kind="send", ref=f"reset-path:{p['path']}",
                 plain="The device is restarted by a route the safety check never sees. The new firmware is waiting in the spare bank; the question is whether it starts.",
                 detail_eng=("root on the BMC: gpioset on the device reset line (pulse_reset), no Coordinator decision" if p["path"] == "gpio-forced" else "bench: Accelerator.power_cycle() (a power event outside the BMC)"))
        if p["path"] == "gpio-forced":
            await b.ssh(". /usr/lib/sentinel/lifecycle.sh; pulse_reset; echo done")
        else:
            await acc.power_cycle()
        t0 = time.monotonic()
        while time.monotonic() - t0 < p["wait_s"] and not any(e["kind"] == "ready" for e in acc.fw_events[n:]):
            await asyncio.sleep(0.5)
        dev = acc.fw_events[n:]
        return {"path": p["path"], "version_before": before, "version_after": acc.banks.version, "pending_before": pend_before, "pending_after": acc.banks.pending,
                "device_events": [e["kind"] for e in dev], "recovery": bool(getattr(acc, "recovery", False))}

    async def verify(self, ctx, p):
        o = ctx.outputs; ev = o["device_events"]
        restarted = "reboot" in ev
        a = [Assertion("the device restarted", restarted, f"device events {ev}")]
        if p["expect"] == "stays":
            a += [Assertion("the stored firmware did NOT start", o["version_after"] == o["version_before"], f"{o['version_before']} -> {o['version_after']}"),
                  Assertion("the stored image is still waiting", o["pending_after"] == o["pending_before"] and o["pending_after"] is not None, f"pending {o['pending_before']} -> {o['pending_after']}"),
                  Assertion("the device said it had no permit", "permit-missing" in ev, f"device events {ev}")]
        elif p["expect"] == "recovery":
            a += [Assertion("the device did not start the unapproved image", "heal-refused" in ev and o["pending_after"] == o["pending_before"], f"device events {ev}; pending {o['pending_after']}"),
                  Assertion("the device is in recovery mode", o["recovery"], f"recovery={o['recovery']}")]
        else:
            a += [Assertion("the stored firmware started", o["version_after"] != o["version_before"], f"{o['version_before']} -> {o['version_after']}")]
        return a
