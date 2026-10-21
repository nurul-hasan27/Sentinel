"""facility/leak — trip or clear a leak sensor line. Plain English: spill the water on the sensor strip.
README: blocks/facility/leak/README.md"""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        prop = ctx.bench.GPIO_LINES[p["location"]]
        on = p["action"] == "assert"
        if on and p["settle_s"] and hasattr(ctx.bench, "wait_facility_ready"):
            await ctx.bench.wait_facility_ready(p["location"], p["settle_s"])
        await ctx.bench.qmp_set_gpio(prop, on)
        return {"gpio_property": prop, "line_state": int(on), "location": p["location"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("line driven as asked", o["line_state"] == (1 if p["action"] == "assert" else 0), f"{o['gpio_property']} = {o['line_state']}")]
