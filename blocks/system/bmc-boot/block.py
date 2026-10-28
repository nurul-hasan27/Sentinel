"""system/bmc-boot — start the emulated BMC and wait for Redfish. Plain English: switch the BMC on.
README: blocks/system/bmc-boot/README.md"""
import time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        t0 = time.monotonic()
        ctx.emit(title_plain="Starting the emulated BMC", result="QEMU launched", frm="operator", to="qemu-host",
                 kind="send", ref="bmc-boot:start", plain="We press the power button on the emulated BMC.")
        ctx.bench.image_name = p.get("image", "current")
        await ctx.bench.start_qemu(p["execute_in_place"], lanes=p["lanes"], **({"tpm": True} if p.get("tpm") else {}))
        await ctx.bench.wait_redfish(p["timeout_s"])
        if p.get("settle_s"):
            await ctx.bench.settle(p["settle_s"])   # late boot services finish before the story starts (a story option; also used to test a boot-load hypothesis)
        if p.get("ssh", True):
            await ctx.bench.open_ssh_probes()
        return {"boot_seconds": round(time.monotonic() - t0, 1), "redfish_ready": True}

    async def verify(self, ctx, p):
        return [Assertion("redfish ready", ctx.outputs.get("redfish_ready") is True)]
