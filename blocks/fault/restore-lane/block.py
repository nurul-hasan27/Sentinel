"""fault/restore-lane — repair a lane. Plain English: reconnect the cable."""
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        ctx.bench.accel.lanes[p["lane"]].cut = False
        ctx.bench.lane_manager.restore(p["lane"])
        ctx.emit(title_plain=f"Cable reconnected: {p['lane']}", result="lane usable again", frm="emu-gpu", to=p["lane"].replace("serial-", "lane-"),
                 kind="process", ref=f"restore:{p['lane']}", plain="The cut cable is repaired.")
        return {"restored_lane": p["lane"]}

    async def verify(self, ctx, p):
        return [Assertion("lane is connected", ctx.bench.accel.lanes[p["lane"]].cut is False)]
