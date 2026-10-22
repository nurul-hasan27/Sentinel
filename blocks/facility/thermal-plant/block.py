"""facility/thermal-plant — start or read the pretend rack (a MODEL). Plain English: the cooling flight simulator. README: blocks/facility/thermal-plant/README.md"""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; a = p["action"]
        if a == "start":
            b.start_thermal(on_bmc_loss=p["board_on_bmc_loss"], port=p["port"])
            ctx.emit(title_plain="The pretend rack and host start (a model, not real hardware)", result=f"fans stop when the BMC is gone: {p['board_on_bmc_loss']}", frm="operator", to="thermal-plant", kind="send", ref="thermal:start",
                     plain="A small model of the rack's temperature and a pretend host with a workload. What real fans do while a real BMC resets is NOT known; the model's setting says what to assume.")
        svc = getattr(b, "thermal", None)
        if svc is None: raise RuntimeError("the thermal model is not running: use action start first")
        if a == "set-pumps": svc.plant.pumps_ok = p["pumps_ok"]
        st = svc.state(); pl, ho = st["plant"], st["host"]
        return {"temp_c": pl["temp_c"], "max_temp_c": pl["max_temp_c"], "fan_duty_effective": pl["fan_duty_effective"], "host_tripped": ho["tripped"],
                "work_done_s": ho["work_done_s"], "alarms": ho["alarms"], "model": True}

    async def verify(self, ctx, p):
        o = ctx.outputs; r = [Assertion("it is a model, and says so", o["model"] is True)]
        if p["max_temp_below"]: r.append(Assertion(f"the rack never reached {p['max_temp_below']} C", o["max_temp_c"] < p["max_temp_below"], f"highest {o['max_temp_c']} C"))
        if p["work_still_running"]: r.append(Assertion("the host's work was not lost", not o["host_tripped"], f"tripped={o['host_tripped']}, work done {o['work_done_s']} s"))
        return r
