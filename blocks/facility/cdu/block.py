"""facility/cdu — attach the pretend cooling unit. Plain English: put the training dummy in place. SIMULATOR (ADR 0022).
README: blocks/facility/cdu/README.md"""
import asyncio, json, urllib.request
from sentinel.sdk import Assertion, Block


def _get(port: int, path: str) -> dict:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
        return json.loads(r.read())


class Impl(Block):
    async def run(self, ctx, p):
        srv = ctx.bench.start_cdu(pumps=p["pumps"], port=p["port"])
        cdu = await asyncio.to_thread(_get, srv.port, "/redfish/v1/ThermalEquipment/CDUs/1")
        valve = await asyncio.to_thread(_get, srv.port, "/redfish/v1/Chassis/CDU/Controls/PrimaryValve")
        ctx.emit(title_plain="Pretend cooling unit attached (simulator)", result=f"{p['pumps']} pumps, valve {valve['SetPoint']} % open, health {cdu['Status']['Health']}",
                 frm="operator", to="cdu-sim", kind="process", ref="cdu:attached", plain="A pretend water-cooling cabinet is now running next to the emulated BMC. It is a simulator, not real hardware.",
                 detail_eng=f"emulators/cdu on 0.0.0.0:{srv.port}; the BMC reaches it at 10.0.2.2:{srv.port}; Redfish tree shaped like the DMTF public-cooling-unit mockup.")
        return {"cdu_port": srv.port, "pumps": p["pumps"], "valve_setpoint": valve["SetPoint"], "health": cdu["Status"]["Health"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("cooling unit answers and is healthy", o["health"] == "OK", f"health {o['health']}"),
                Assertion("valve starts open", o["valve_setpoint"] == 100, f"valve at {o['valve_setpoint']} %")]
