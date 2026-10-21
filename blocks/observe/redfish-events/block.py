"""observe/redfish-events — wait for a named event on the BMC's live (SSE) stream. Plain English: listen for the announcement.
README: blocks/observe/redfish-events/README.md"""
import asyncio, time
from sentinel.sdk import Assertion, Block


def _is_sse(e: dict) -> bool:
    return e.get("source", {}).get("probe") == "redfish" and e.get("title_plain") == "The BMC pushed an event"


class Impl(Block):
    async def run(self, ctx, p):
        t0 = time.monotonic(); hits = []
        while time.monotonic() - t0 < p["wait_s"]:
            hits = [e for e in ctx.emitter.events if _is_sse(e) and p["message_id"] in (e.get("result", "") + e.get("detail_eng", ""))]
            if len(hits) >= p["min_count"]: break
            await asyncio.sleep(0.2)
        latency = None
        if hits and p["anchor"]:
            anchors = [e for e in ctx.emitter.events if p["anchor"] in e.get("title_plain", "") and e["seq"] < hits[0]["seq"]]
            if anchors: latency = round((hits[0]["t_ms"] - anchors[-1]["t_ms"]) / 1000, 2)
        return {"events_seen": len(hits), "latency_s": latency, "first_event": hits[0]["result"][:200] if hits else None}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion(f"the stream carried {p['message_id']}", o["events_seen"] >= p["min_count"], f"saw {o['events_seen']}, wanted {p['min_count']}")]
        if p["within_s"] and p["anchor"]:
            a.append(Assertion(f"within {p['within_s']} s of '{p['anchor']}'", o["latency_s"] is not None and o["latency_s"] <= p["within_s"], f"latency {o['latency_s']} s"))
        return a
