"""facility/power-surge — a surge hits the pretend rack; measure the BMC's response (P08, F6). MODEL, not real hardware.
Plain English: turn the rack's appetite up and time how fast the BMC says 'no more than this'. README: blocks/facility/power-surge/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block

LEDGER = "/var/lib/sentinel/ledger.jsonl"


def analyse(series, budget_w, t_start, observe_s):
    """series: [(t, power, demand, cap)] with t in model seconds. Returns timing facts for the window [t_start, t_start + observe_s]."""
    win = [s for s in series if t_start <= s[0] <= t_start + observe_s]
    peak = max((s[1] for s in win), default=0.0)
    over = [s for s in win if s[1] > budget_w]
    first_over = (over[0][0] - t_start) if over else None
    under_after = stays = None
    if over:
        after = [s for s in win if s[0] > over[0][0] and s[1] <= budget_w]
        if after:
            under_after = after[0][0] - over[0][0]
            stays = all(s[1] <= budget_w for s in win if s[0] >= after[0][0])
        else:
            stays = False
    else:
        stays = True
    return {"peak_w": round(peak, 1), "first_over_s": None if first_over is None else round(first_over, 2), "under_after_s": None if under_after is None else round(under_after, 2), "stays_under": stays}


LABEL = "rack power model of ours (fixed numbers, docs/adr/0043-surge-capping-policy.md): not real hardware"


class Impl(Block):
    def _keep_curve(self, ctx, rack, t_start, a, cap_w):
        """Keep the model's power curve with the run (power.json), so the console can draw it from the real run. Never raises: evidence must not break a run."""
        try:
            with rack.lock:
                rack._advance(); series = [list(x) for x in rack.series if x[0] >= t_start - 5]
                events = [e for e in rack.log if e["kind"] in ("load", "cap", "cap-ignored")]
            cap_on = next((x[0] for x in series if x[3] > 0), None)
            doc = {"model": True, "label": LABEL, "budget_w": rack.budget_w, "samples": series, "marks": {"surge_s": round(t_start, 2), "cap_set_s": cap_on},
                   "peak_w": a["peak_w"], "first_over_s": a["first_over_s"], "under_after_s": a["under_after_s"], "cap_w": cap_w, "events": [{"kind": e["kind"], **{k: v for k, v in e.items() if k in ("load_pct", "cap_w", "asked_w")}} for e in events]}
            import json
            from pathlib import Path
            (Path(ctx.bench.run_dir) / "power.json").write_text(json.dumps(doc))
        except Exception:
            pass

    async def run(self, ctx, p):
        b = ctx.bench
        rack = b.power.rack
        code, n0 = await b.ssh(f"wc -l < {LEDGER}")
        n0 = int(n0.strip() or 0)
        rack.set_cap_fail(p["cap_fail"])
        with rack.lock:
            rack._advance(); t_start = rack.clock() - rack._t0
        ctx.emit(title_plain=f"Surge: the rack suddenly wants {p['load_pct']:.0f} % of its power budget", result=f"over {p['ramp_s']} s" + (" (the limiter will ignore a cap)" if p["cap_fail"] else ""), frm="operator", to="power-model", kind="send", ref="surge:start",
                 plain="The pretend workload asks for more power than the budget allows.")
        rack.set_load(p["load_pct"], p["ramp_s"])
        await asyncio.sleep(p["observe_s"])
        with rack.lock:
            rack._advance(); series = list(rack.series); now_t = rack.clock() - rack._t0
            cap_w = rack.cap_w; energy = rack.energy_j
        a = analyse(series, rack.budget_w, t_start, p["observe_s"])
        code, tail = await b.ssh(f"tail -n +{n0 + 1} {LEDGER}")
        entries = []
        for line in tail.splitlines():
            try: entries.append(json.loads(line))
            except json.JSONDecodeError: pass
        chain = [e["type"] for e in entries if e["type"] in ("facility_received", "verdict", "actuation", "escalation") and (e["body"].get("kind") == "power" or e["body"].get("step") in ("set_power_cap", "release_power_cap") or e["body"].get("failed_step") in ("set_power_cap", "release_power_cap") or e["body"].get("rule", "").startswith("power-"))]
        cap_steps = [e for e in entries if e["type"] == "actuation" and e["body"].get("step") == "set_power_cap"]
        cap_ok = bool(cap_steps) and cap_steps[0]["body"].get("ok") is True
        escalated = any(e["type"] == "escalation" and e["body"].get("failed_step") == "set_power_cap" for e in entries)
        ctx.emit(title_plain=("The BMC capped the rack at " + f"{cap_w:.0f} W" if cap_w else "The BMC did not manage to cap the rack") + f" - peak {a['peak_w']:.0f} W, back under budget after {a['under_after_s']} s",
                 result=f"ledger: {' > '.join(chain) or 'nothing'}", frm="bmc", to="operator", kind="result", status="ok" if (cap_ok != p["cap_fail"]) else "fail", ref="surge:result",
                 plain="The BMC's decision chain for the surge is in its evidence ledger: the report, the verdict, the step that set the cap, and (if the cap failed) an escalation.")
        removed = None
        if p["release"]:
            rack.set_load(p["back_to_pct"], 0)
            t1 = time.monotonic()
            while time.monotonic() - t1 < p["release_wait_s"]:
                if rack.cap_w is None or p["cap_fail"]:
                    if rack.cap_w is None: removed = round(time.monotonic() - t1, 1)
                    break
                await asyncio.sleep(1)
            if not p["cap_fail"]:
                ctx.emit(title_plain="The load is normal again" + (f": the BMC removed the cap after {removed} s" if removed is not None else ": the BMC did not remove the cap in time"), result="cap removed" if removed is not None else "cap still set",
                         frm="bmc", to="power-model", kind="result", status="ok" if removed is not None else "fail", ref="surge:release", plain="Once the load that wants to run stayed low for a while, the BMC lifted the cap.")
        rack.set_cap_fail(False)
        self._keep_curve(ctx, rack, t_start, a, cap_w)
        return {**a, "budget_w": rack.budget_w, "cap_w": cap_w, "cap_step_ok": cap_ok, "escalated": escalated, "ledger_chain": chain, "cap_removed_s": removed, "energy_j": round(energy, 0)}

    async def verify(self, ctx, p):
        o = ctx.outputs
        if p["cap_fail"]:
            return [Assertion("the rack went over budget", o["first_over_s"] is not None, f"peak {o['peak_w']} W of {o['budget_w']} W"),
                    Assertion("the failed cap is recorded as failed", not o["cap_step_ok"] and "actuation" in o["ledger_chain"], f"chain {o['ledger_chain']}"),
                    Assertion("an escalation was raised", o["escalated"], "escalation entry in the ledger")]
        a = [Assertion("the rack went over budget before the cap", o["first_over_s"] is not None, f"peak {o['peak_w']} W of {o['budget_w']} W"),
             Assertion("the cap was set and read back", o["cap_step_ok"] and o["cap_w"] is not None, f"cap {o['cap_w']} W"),
             Assertion(f"back under budget within {p['max_under_s']} s of going over", o["under_after_s"] is not None and o["under_after_s"] <= p["max_under_s"], f"{o['under_after_s']} s"),
             Assertion("the draw stays under budget afterwards", bool(o["stays_under"]), f"observed up to {p['observe_s']} s"),
             Assertion("the ledger shows report, verdict and cap step", all(t in o["ledger_chain"] for t in ("facility_received", "verdict", "actuation")), f"chain {o['ledger_chain']}")]
        if p["release"]: a.append(Assertion("the cap was removed after the load returned to normal", o["cap_removed_s"] is not None, f"{o['cap_removed_s']} s"))
        return a
