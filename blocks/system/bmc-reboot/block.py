"""system/bmc-reboot — restart the emulated BMC. Plain English: power-cycle and wait."""
import time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        t0 = time.monotonic()
        ctx.emit(title_plain=f"Restarting the BMC ({p['mode']})", result="reboot requested", frm="operator", to="qemu-host",
                 kind="send", ref="bmc-reboot:start")
        await ctx.bench.reboot(p["mode"], p["timeout_s"])
        return {"reboot_seconds": round(time.monotonic() - t0, 1)}

    async def verify(self, ctx, p):
        return [Assertion("came back", ctx.outputs.get("reboot_seconds", 0) > 0)]
