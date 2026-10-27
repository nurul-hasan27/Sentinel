"""facility/power-model — attach the pretend rack power meter and limiter. Plain English: put the power dummy in place. MODEL, not real hardware (ADR 0043).
README: blocks/facility/power-model/README.md"""
import asyncio, json, urllib.request
from sentinel.sdk import Assertion, Block


def _get(port: int, path: str) -> dict:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
        return json.loads(r.read())


class Impl(Block):
    async def run(self, ctx, p):
        srv = ctx.bench.start_power(budget_w=p["budget_w"], load_pct=p["load_pct"], port=p["port"])
        pc = (await asyncio.to_thread(_get, srv.port, "/redfish/v1/Chassis/Rack/Power"))["PowerControl"][0]
        ctx.emit(title_plain="Pretend rack power attached (model)", result=f"budget {pc['PowerAllocatedWatts']:.0f} W, drawing {pc['PowerConsumedWatts']:.0f} W, no cap",
                 frm="operator", to="power-model", kind="process", ref="power:attached",
                 plain="A pretend electricity meter and limiter for one rack now runs next to the emulated BMC. It is a model with fixed numbers, not real hardware.",
                 detail_eng=f"emulators/power on 0.0.0.0:{srv.port}; the BMC reaches it at 10.0.2.2:{srv.port}; Redfish Power shape, PowerControl[0].")
        return {"power_port": srv.port, "budget_w": pc["PowerAllocatedWatts"], "power_w": pc["PowerConsumedWatts"], "cap_w": pc["PowerLimit"]["LimitInWatts"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("the power model answers", o["budget_w"] == p["budget_w"], f"budget {o['budget_w']} W"),
                Assertion("it starts under budget with no cap", o["power_w"] < o["budget_w"] and o["cap_w"] is None, f"{o['power_w']} W, cap {o['cap_w']}")]
