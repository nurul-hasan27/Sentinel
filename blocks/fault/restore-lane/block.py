"""fault/restore-lane — repair a lane. Plain English: reconnect the cable."""
import time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        ctx.bench.accel.lanes[p["lane"]].cut = False
        if p.get("forget_eid"):                                   # the device lost power while unplugged: it no longer knows the address the BMC gave it
            ctx.bench.accel.reset_endpoint(p["lane"])          # P09: it also ignores everything but control messages until the bus owner gives it an id again
        ctx.bench.lane_manager.restore(p["lane"])
        ctx.bench.lane_restored = (p["lane"], time.monotonic())        # P09 deviation 15: signal/cper-replay times the first report back from here
        ctx.emit(title_plain=f"Cable reconnected: {p['lane']}", result="lane usable again", frm="emu-gpu", to=p["lane"].replace("serial-", "lane-"),
                 kind="process", ref=f"restore:{p['lane']}", plain="The cut cable is repaired." + (" The device was power-cycled meanwhile and has forgotten its address." if p.get("forget_eid") else ""))
        return {"restored_lane": p["lane"]}

    async def verify(self, ctx, p):
        return [Assertion("lane is connected", ctx.bench.accel.lanes[p["lane"]].cut is False)]
