"""observe/redfish-get — one real Redfish GET. Plain English: ask the BMC a question."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        r = await ctx.bench.redfish.get(p["uri"])
        return {"http_status": r["status"], "latency_ms": r["latency_ms"], "name": r["body"].get("Name", "")}

    async def verify(self, ctx, p):
        return [Assertion("http 2xx", 200 <= ctx.outputs["http_status"] < 300, f"got {ctx.outputs['http_status']}")]
