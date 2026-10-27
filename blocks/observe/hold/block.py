"""observe/hold — keep the story still for a while (nothing is changed). Plain English: 'give me a minute' with the lights on. README: blocks/observe/hold/README.md"""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        ctx.emit(title_plain=f"Holding for {p['seconds']} s", result="everything keeps running", frm="operator", to="operator", ref="hold:start", plain="The story waits; the emulated BMC and the other parts keep running.")
        t0 = time.monotonic()
        while time.monotonic() - t0 < p["seconds"]:
            await asyncio.sleep(min(1.0, p["seconds"] - (time.monotonic() - t0)))
        held = round(time.monotonic() - t0, 1)
        ctx.emit(title_plain="Hold over", result=f"{held} s", frm="operator", to="operator", ref="hold:end", plain="The wait is over; the story goes on.")
        return {"held_s": held}

    async def verify(self, ctx, p):
        return [Assertion(f"waited at least {p['seconds']} s", ctx.outputs["held_s"] >= p["seconds"] - 0.5, f"{ctx.outputs['held_s']} s")]
