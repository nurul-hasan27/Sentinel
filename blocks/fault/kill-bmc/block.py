"""fault/kill-bmc — freeze, kill or revive one emulated BMC (P08). EMULATED.
Plain English: switch one floor's lights off (for a moment or for good) to see whether the building notices. README: blocks/fault/kill-bmc/README.md"""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench; n = p["instance"]; mode = p["mode"]
        if n == 0:
            raise RuntimeError("instance 0 is the main BMC: use a satellite, or stop the main BMC with lifecycle/bmc-recover")
        sat = b.satellites.get(n) if hasattr(b, "satellites") else None
        if sat is None: raise RuntimeError(f"no satellite {n}: start it with scale/satellite first")
        ctx.emit(title_plain=f"BMC {n}: {mode}", result=mode, frm="operator", to=f"bmc{n}", kind="send", ref=f"kill:{n}:{mode}", status="fail" if mode != "resume" else "ok",
                 plain={"pause": "The emulated BMC is frozen: it answers nothing but remembers everything.", "resume": "The frozen BMC runs again.", "kill": "The emulated BMC's process is ended: it is gone."}[mode])
        if mode == "pause": await sat.pause()
        elif mode == "resume": await sat.resume()
        else: sat.kill()
        return {"instance": n, "mode": mode, "state": sat.state}

    async def verify(self, ctx, p):
        want = {"pause": "paused", "resume": "running", "kill": "killed"}[p["mode"]]
        return [Assertion(f"the BMC is now {want}", ctx.outputs["state"] == want, f"state {ctx.outputs['state']}")]
