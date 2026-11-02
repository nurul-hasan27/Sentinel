"""trust/attach-device — plug in a pretend device with a chosen identity. Plain English: the visitor arrives at the door."""
import asyncio, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        devs = [(p["identity"], p["lane"])]
        if p["second_identity"] != "none":
            devs.append((p["second_identity"], p["second_lane"]))
        if len({l for _, l in devs}) != len(devs):
            raise RuntimeError("two devices need two different lanes")
        accs = {}
        for i, (ident, lane) in enumerate(devs):
            accs[lane] = await b.start_spdm_device(ident, lane, eid=9 + i)
            if p.get("lane_rate_bps"): accs[lane].set_rate(p["lane_rate_bps"])
            if p.get("firmware") and i == 0:                 # P07: the first device also carries two firmware banks and answers PLDM firmware update (type 5)
                b.enable_device_firmware(accs[lane], p["firmware"], dark_s=p["firmware_dark_s"], max_xfer=p["firmware_xfer"], lane_cut_on_activate_s=p.get("firmware_lane_cut_s", 0.0))
        mapping = await b.bring_up_lanes([l for _, l in devs])
        b.lane_map = mapping
        ctx.emit(title_plain="Device(s) attached", result="; ".join(f"{ident} on {lane}" for ident, lane in devs), frm="emu-gpu", to="lane-a", kind="process", ref="trust-device:attached",
                 plain="The pretend device is plugged in. Next the BMC introduces itself and starts asking who the device is.")
        t0 = time.monotonic()
        patience = p["wait_s"] if p["expect_asks"] == "yes" else min(p["wait_s"], 25)     # on a BMC that never asks, wait just long enough to be sure
        while time.monotonic() - t0 < patience:
            asked_now = [a.spdm.requests > 0 for a in accs.values() if a.spdm is not None]
            if p["expect_asks"] == "first_only":
                if any(asked_now):
                    await asyncio.sleep(8)        # give the BMC time to (fail to) reach the other device before counting
                    break
            elif p["expect_asks"] != "no" and all(a.spdm is not None and (a.spdm.requests > 0 or ident == "silent") for (ident, _), a in zip(devs, accs.values())):
                break
            await asyncio.sleep(0.5)
        seen = {lane: (a.spdm.requests if a.spdm else 0) for lane, a in accs.items()}
        return {"devices": [{"identity": i, "lane": l} for i, l in devs], "spdm_requests": seen, "lane_map": mapping, "firmware": p.get("firmware") or None}

    async def verify(self, ctx, p):
        o = ctx.outputs
        silent = {d["lane"] for d in o["devices"] if d["identity"] == "silent"}
        asked = all(n > 0 for l, n in o["spdm_requests"].items() if l not in silent)
        if p["expect_asks"] == "first_only":      # which device the BMC reaches first depends on boot order; the other one is never reached
            asked_lanes = [l for l, n in o["spdm_requests"].items() if n > 0]
            return [Assertion("the BMC verified exactly one of the two devices", len(asked_lanes) == 1, f"requests per lane: {o['spdm_requests']}"),
                    Assertion("the other device was never asked (its socket could not be created)", len(asked_lanes) == 1 and len(o["spdm_requests"]) == 2)]
        if p["expect_asks"] == "no":
            return [Assertion("the BMC never asked the device a single identity question (the unfixed BMC does no attestation)", not any(o["spdm_requests"].values()),
                              f"the BMC did ask: {o['spdm_requests']}")]
        return [Assertion("the BMC started asking identity questions", asked,
                          "the BMC never sent an SPDM request: is spdmd running and does mctpd list the device as supporting SPDM?")]
