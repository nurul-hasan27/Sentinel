"""signal/accelerator — attach the emulated accelerator on one or two lanes. Plain English: plug the fake GPU in."""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        lanes = [p["primary_lane"]] + ([] if p["second_lane"] in ("none", p["primary_lane"]) else [p["second_lane"]])
        acc = await ctx.bench.start_accelerator(lanes, vendor=p["vendor"])
        from accelerator.lanemanager import LaneManager
        ctx.bench.lane_manager = LaneManager(acc, lanes, retries=p["retries"], ack_timeout_s=p["ack_timeout_s"],
                                             notify=ctx.bench.lane_notify)
        ctx.emit(title_plain="Accelerator attached", result=f"lanes: {', '.join(lanes)}", frm="emu-gpu", to="lane-a", kind="process", ref="accelerator:attached",
                 plain="The fake accelerator is plugged into the BMC; now we wait for the BMC to introduce itself.")
        t0 = time.monotonic(); seen = 0
        while time.monotonic() - t0 < p["discovery_timeout_s"]:
            seen = len(acc.terminus.seen)
            if seen: break
            await asyncio.sleep(0.5)
        return {"lanes": lanes, "discovery_seen": seen > 0, "requests_from_bmc": seen}

    async def verify(self, ctx, p):
        if not p["require_discovery"]:
            return []
        return [Assertion("BMC discovered the accelerator", ctx.outputs["discovery_seen"],
                          "the BMC never sent a PLDM request over the lane: check that the lane is up on the BMC (mctp link) and mctpd registered the endpoint")]
