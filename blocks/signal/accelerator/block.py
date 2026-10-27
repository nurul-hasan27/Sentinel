"""signal/accelerator — attach the emulated accelerator on one or two lanes. Plain English: plug the fake GPU in."""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        lanes = []
        for l in (p["primary_lane"], p["second_lane"], p["third_lane"]):      # failover order = this order
            if l != "none" and l not in lanes:
                lanes.append(l)
        acc = await ctx.bench.start_accelerator(lanes, vendor=p["vendor"])
        from accelerator.lanemanager import LaneManager
        ctx.bench.lane_manager = LaneManager(acc, lanes, retries=p["retries"], ack_timeout_s=p["ack_timeout_s"],
                                             notify=ctx.bench.lane_notify)
        mapping = await ctx.bench.bring_up_lanes(lanes)
        ctx.bench.lane_map = mapping
        ctx.emit(title_plain="Accelerator attached", result=f"lanes: {', '.join(lanes)}" + "".join(f" ({k} = {v['iface']}, EID {v['eid']})" for k, v in mapping.items()), frm="emu-gpu", to="lane-a", kind="process", ref="accelerator:attached",
                 plain="The fake accelerator is plugged into the BMC; now we wait for the BMC to introduce itself.")
        t0 = time.monotonic(); seen = 0
        while time.monotonic() - t0 < p["discovery_timeout_s"]:
            seen = len(acc.terminus.seen)
            if (2, 0x51) in acc.terminus.seen: break          # pldmd asked for our PDRs: its discovery of us is nearly done
            await asyncio.sleep(0.5)
        # settle: pldmd must finish its introduction before it accepts events; wait until it stops asking (1.5 s quiet)
        quiet_since, last = time.monotonic(), len(acc.terminus.seen)
        while seen and time.monotonic() - quiet_since < 1.5 and time.monotonic() - t0 < p["discovery_timeout_s"]:
            await asyncio.sleep(0.25)
            if len(acc.terminus.seen) != last:
                last, quiet_since = len(acc.terminus.seen), time.monotonic()
        # Every attached lane must have been discovered by pldmd, not only the first: a report sent on a lane pldmd has not finished
        # discovering gets no acknowledgement (found in P05: three-lane-failover failed when the first report after a switch went to a
        # lane that was still being discovered). Best effort up to the same timeout; the first lane alone decides require_discovery.
        late = [n for n in lanes if (2, 0x51) not in acc.lanes[n].pldm_requests]
        while late and time.monotonic() - t0 < p["discovery_timeout_s"]:
            await asyncio.sleep(0.5)
            late = [n for n in late if (2, 0x51) not in acc.lanes[n].pldm_requests]
        if len(lanes) > 1:
            q_since, lastn = time.monotonic(), sum(len(acc.lanes[n].pldm_requests) for n in lanes)
            while time.monotonic() - q_since < 1.5 and time.monotonic() - t0 < p["discovery_timeout_s"]:
                await asyncio.sleep(0.25)
                nown = sum(len(acc.lanes[n].pldm_requests) for n in lanes)
                if nown != lastn: lastn, q_since = nown, time.monotonic()
        seen = len(acc.terminus.seen)
        return {"lanes": lanes, "discovery_seen": seen > 0, "requests_from_bmc": seen, "lane_map": mapping}

    async def verify(self, ctx, p):
        if not p["require_discovery"]:
            return []
        return [Assertion("BMC discovered the accelerator", ctx.outputs["discovery_seen"],
                          (f"the BMC sent {ctx.outputs['requests_from_bmc']} PLDM requests over the lane" if ctx.outputs["discovery_seen"] else
                           "the BMC never sent a PLDM request over the lane: check that the lane is up on the BMC (mctp link) and mctpd registered the endpoint"))]
