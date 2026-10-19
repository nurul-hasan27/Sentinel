"""fault/cut-lane — break a lane. Plain English: cut the cable."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        lane = ctx.bench.accel.lanes.get(p["lane"])
        if lane is None: raise RuntimeError(f"lane {p['lane']} is not attached")
        lane.cut = True
        ctx.emit(title_plain=f"Cable cut: {p['lane']}", result="frames on this lane are now lost", frm="emu-gpu", to=p["lane"].replace("serial-", "lane-"),
                 kind="process", status="fail", ref=f"cut:{p['lane']}", plain="One of the two cables has just been cut; anything sent on it disappears.")
        return {"cut_lane": p["lane"]}

    async def verify(self, ctx, p):
        return [Assertion("lane is cut", ctx.bench.accel.lanes[p["lane"]].cut is True)]
