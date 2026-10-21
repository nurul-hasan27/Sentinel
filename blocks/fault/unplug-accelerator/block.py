"""fault/unplug-accelerator — disconnect the pretend accelerator. Plain English: pull the card out of the slot."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        await ctx.bench.stop_accelerator()
        ctx.emit(title_plain="The accelerator is unplugged", result="its lane connections are closed", frm="operator", to="emu-gpu", kind="process", ref="unplug:accelerator",
                 plain="The accelerator that was sending error reports is disconnected. The BMC will notice the silence; a different part can now be plugged in.")
        return {"unplugged": True}

    async def verify(self, ctx, p):
        return [Assertion("no accelerator is attached any more", getattr(ctx.bench, "accel", None) is None)]
