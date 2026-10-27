"""scale/failover-check — watch the partner take over after the Active BMC was stopped (P08, A2). EMULATED, prototype.
Plain English: time how long the co-pilot needs to take the controls, and check he kept the checklist. README: blocks/scale/failover-check/README.md"""
import asyncio, time
from sentinel.peer import peer_state
from sentinel.sdk import Assertion, Block
from sentinel.satellite import ports_for
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("peer_leak_block", Path(__file__).resolve().parents[1] / "peer-leak" / "block.py")
_leak = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_leak)
COORD = _leak.COORD


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        pair = getattr(b, "pair", None)
        if not pair: raise RuntimeError("no pair: run scale/peer-pair first")
        old, new = pair["active"], pair["passive"]
        s_old, s_new = b.satellites[old], b.satellites[new]
        if s_old.stopped_at is None: raise RuntimeError(f"BMC {old} was not stopped: use fault/kill-bmc (pause or kill) first")
        t_stop = s_old.stopped_at
        imminent = takeover = None
        while time.monotonic() - t_stop < p["watch_s"]:
            st = await peer_state(new)
            now = time.monotonic() - t_stop
            if st:
                if st["imminent"] and imminent is None: imminent = round(now, 1)
                if st["role"] == "active": takeover = round(now, 1); break
            await asyncio.sleep(0.5)
        out = {"new_active": new, "old_active": old, "imminent_after_s": imminent, "takeover_s": takeover, "holds": [], "inherited_entries": 0, "takeover_entries": 0,
               "demote_s": None, "dual_active_s": None, "old_role_after": None}
        if takeover is None: return out
        ctx.emit(title_plain=f"BMC {new} warned after {imminent} s and is in charge after {takeover} s", result=f"takeover {takeover} s after BMC {old} stopped", frm=f"bmc{new}", to="operator", kind="result", ref="failover:takeover",
                 plain="The waiting BMC noticed its partner was silent, warned that it would take over, and then took over.")
        await asyncio.sleep(2)                                  # the Coordinator writes the takeover entries a moment after the role changes
        code, hout = await s_new.ssh(f"busctl call {COORD} Holds 2>&1")
        out["holds"] = _leak.parse_holds(hout)
        code, cnt = await s_new.ssh("grep -c '\"type\":\"hold_inherited\"' /var/lib/sentinel/ledger.jsonl; grep -c '\"type\":\"peer_takeover\"' /var/lib/sentinel/ledger.jsonl; true")
        nums = [int(x) for x in cnt.split() if x.isdigit()]
        out["inherited_entries"], out["takeover_entries"] = (nums + [0, 0])[:2]
        ctx.emit(title_plain=f"On BMC {new} the open holds are: {', '.join(out['holds']) or 'none'}", result=f"{out['inherited_entries']} inherited entries, {out['takeover_entries']} takeover entry", frm=f"bmc{new}", to="operator", kind="result", ref="failover:holds",
                 plain="The new BMC in charge kept the safety hold that the old one had open, and wrote down in its own ledger where the hold came from.")
        if p["resume_old"]:
            await s_old.resume()
            t_res = time.monotonic()
            dual = 0.0; last = t_res; demote = None
            while time.monotonic() - t_res < 30:
                a, c = await peer_state(old), await peer_state(new)
                now = time.monotonic()
                if a and c and a["role"] == "active" and c["role"] == "active": dual += now - last
                last = now
                if a and a["role"] == "passive": demote = round(now - t_res, 1); out["old_role_after"] = "passive"; break
                await asyncio.sleep(0.5)
            out["demote_s"], out["dual_active_s"] = demote, round(dual, 1)
            ctx.emit(title_plain=f"The old BMC {old} " + (f"stepped down {demote} s after it woke up" if demote is not None else "did not step down"), result=f"both claimed to be in charge for {round(dual,1)} s", frm=f"bmc{old}", to=f"bmc{new}",
                     kind="result", status="ok" if demote is not None else "fail", ref="failover:demote", plain="The BMC that was frozen woke up, heard that its partner had taken over, and stepped down: the one that took over wins.")
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion(f"the partner took over within {p['max_takeover_s']} s", o["takeover_s"] is not None and o["takeover_s"] <= p["max_takeover_s"], f"takeover after {o['takeover_s']} s"),
             Assertion("a failover warning came before the takeover", o["imminent_after_s"] is not None and o["takeover_s"] is not None and o["imminent_after_s"] < o["takeover_s"], f"warning after {o['imminent_after_s']} s")]
        if o["takeover_s"] is not None:
            for h in p["expect_holds"]: a.append(Assertion(f"hold '{h}' is open on the new BMC in charge", h in o["holds"], f"holds {o['holds']}"))
            a.append(Assertion("the new BMC wrote takeover and inherited-hold entries", o["takeover_entries"] >= 1 and o["inherited_entries"] >= len(p["expect_holds"]), f"{o['takeover_entries']} takeover, {o['inherited_entries']} inherited"))
        if p["resume_old"]:
            a += [Assertion(f"the old BMC stepped down within {p['max_demote_s']} s", o["demote_s"] is not None and o["demote_s"] <= p["max_demote_s"], f"{o['demote_s']} s"),
                  Assertion(f"two BMCs claimed to be in charge for at most {p['max_dual_active_s']} s", o["dual_active_s"] is not None and o["dual_active_s"] <= p["max_dual_active_s"], f"{o['dual_active_s']} s")]
        return a
