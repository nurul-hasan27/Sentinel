"""facility/pump-fail — fail or restore a pump of the pretend cooling unit. Plain English: pull the plug on a pump.
README: blocks/facility/pump-fail/README.md"""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        srv = getattr(ctx.bench, "cdu", None)
        if srv is None: raise RuntimeError("no cooling unit is attached: use facility/cdu first")
        (srv.cdu.fail_pump if p["mode"] == "fail" else srv.cdu.restore_pump)(p["pump"])
        return {"pump": p["pump"], "pump_health": srv.cdu.pumps[p["pump"]], "flow_lpm": srv.cdu.flow_lpm()}

    async def verify(self, ctx, p):
        want = "Critical" if p["mode"] == "fail" else "OK"
        return [Assertion("pump is in the asked state", ctx.outputs["pump_health"] == want, f"pump {p['pump']} health {ctx.outputs['pump_health']}")]
