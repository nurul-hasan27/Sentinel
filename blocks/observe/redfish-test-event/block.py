"""observe/redfish-test-event — labelled TEST event round trip over Redfish SSE. Plain English: ring the test bell."""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        t0 = time.monotonic()
        r = await ctx.bench.submit_test_event()
        seen = False
        while time.monotonic() - t0 < p["timeout_s"] and not seen:
            seen = any("TEST event" in e["result"] and e["source"]["probe"] == "redfish" and e["title_plain"] == "The BMC pushed an event" for e in ctx.emitter.events)
            if not seen: await asyncio.sleep(0.1)
        return {"sse_received": seen, "sse_latency_ms": int((time.monotonic() - t0) * 1000), "post_status": r["status"]}

    async def verify(self, ctx, p):
        return [Assertion("event came back on the stream", ctx.outputs["sse_received"] is True)]
