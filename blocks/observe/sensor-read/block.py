"""observe/sensor-read — read a BMC health metric from D-Bus. Plain English: look at a gauge."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        return {"value": await ctx.bench.read_metric(p["metric"])}

    async def verify(self, ctx, p):
        return [Assertion("value is a number", isinstance(ctx.outputs.get("value"), (int, float)))]
