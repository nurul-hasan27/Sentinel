"""scale/hold-watch — watch a BMC pair through a takeover: is the hold open on whichever BMC is in charge at every poll, and did any ledger entry get lost (P09 deviation 17). EMULATED, prototype.
Plain English: a second pair of eyes that keeps looking at the checklist the whole time the pilots swap seats. README: blocks/scale/hold-watch/README.md"""
import asyncio, json, time
from sentinel.peer import peer_state
from sentinel.sdk import Assertion, Block
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("peer_leak_block", Path(__file__).resolve().parents[1] / "peer-leak" / "block.py")
_leak = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_leak)
COORD = _leak.COORD
LEDGER, COPY = "/var/lib/sentinel/ledger.jsonl", "/var/lib/sentinel/peer-ledger.jsonl"


def entry_hashes(text: str) -> list[str]:
    """The 'hash' of every readable ledger line, in order."""
    out = []
    for line in text.splitlines():
        try: h = json.loads(line).get("hash")
        except ValueError: continue
        if h: out.append(h)
    return out


def summarise(samples: list[dict], expect: list[str]) -> dict:
    """samples: {t, active (instance or None), holds (list or None)}. Gaps = polls where a BMC was in charge but lacked an expected hold."""
    active = [s for s in samples if s["active"] is not None and s["holds"] is not None]
    gaps = [s for s in active if not all(h in s["holds"] for h in expect)]
    longest = cur = 0.0; prev = None
    for s in samples:
        if s["active"] is None:
            cur += (s["t"] - prev) if prev is not None else 0.0; longest = max(longest, cur)
        else:
            cur = 0.0
        prev = s["t"]
    return {"polls": len(samples), "polls_with_active": len(active), "gap_polls": len(gaps), "first_gap_t": round(gaps[0]["t"], 1) if gaps else None,
            "instances_seen_active": sorted({s["active"] for s in active}), "longest_no_active_s": round(longest, 1)}


def sink_poll(b, i: int, rec: dict, expect: list[str]):
    """One trace event per poll, sourced from the poll's own probe reads (ssh to the BMC in charge: busctl Holds, cat ledger), so the bundle keeps the per-poll record."""
    n, holds = rec["active"], rec["holds"]
    ok = n is not None and holds is not None and all(h in holds for h in expect) and not rec["both_active"]
    who = f"BMC {n} in charge" if n is not None else "no BMC in charge"
    ref = f"holdwatch:poll:{i}"
    text = f"hold-watch poll {i} t={rec['t']} s: {who}, holds {holds}"
    b.sink({"probe": "ssh", "ref": ref, "text": text, "raw": {**rec, "expect": expect, "poll": i},
            "event": {"plane": "scale", "block_id": "scale/hold-watch", "from": "bmc-pair", "to": "operator", "kind": "process", "status": "ok" if ok or n is None else "fail",
                      "title_plain": f"Poll {i}: {who}; holds open: {', '.join(holds) if holds else 'none'}", "result": f"t={rec['t']} s",
                      "plain": "One look at the pair: which BMC is in charge and which holds it has open.", "source": {"probe": "ssh", "ref": ref}}})


async def _one(b, n, cmd, timeout=6.0):
    try: return await asyncio.wait_for(b.satellites[n].ssh(cmd), timeout)
    except Exception: return 1, ""


async def _watch(b, st: dict, interval: float, max_s: float):
    t0 = time.monotonic(); last_active = None
    while not st["stop"] and time.monotonic() - t0 < max_s:
        tick = time.monotonic() - t0
        states = {n: await peer_state(n) for n in (b.pair["active"], b.pair["passive"])}
        act = [n for n, s in states.items() if s and s.get("role") == "active"]
        n = act[0] if len(act) == 1 else None
        holds = None
        if n is not None:
            code, out = await _one(b, n, f"busctl call {COORD} Holds 2>&1")
            holds = _leak.parse_holds(out) if code == 0 else None
            code, led = await _one(b, n, f"cat {LEDGER}")
            if code == 0: st["ledger"][n] = entry_hashes(led)             # last full view of this BMC's own ledger while it was in charge
            if last_active is not None and n != last_active and st["copy_check"] is None:
                code, cp = await _one(b, n, f"cat {COPY}")                 # the new BMC in charge: does its copy hold every entry the old one had?
                old = st["ledger"].get(last_active, []); have = set(entry_hashes(cp)) if code == 0 else set()
                st["copy_check"] = {"old": last_active, "new": n, "old_entries": len(old), "missing": [h for h in old if h not in have], "copy_read": code == 0}
            last_active = n
        rec = {"t": round(tick, 2), "active": n, "holds": holds, "both_active": len(act) > 1}
        st["samples"].append(rec)
        sink_poll(b, len(st["samples"]), rec, st["expect"])
        await asyncio.sleep(interval)


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        if not getattr(b, "pair", None): raise RuntimeError("no pair: run scale/peer-pair first")
        if p["mode"] == "start":
            old = getattr(b, "hold_watch", None)
            if old: old["stop"] = True
            st = {"stop": False, "samples": [], "ledger": {}, "copy_check": None, "expect": list(p["expect_holds"])}
            st["task"] = asyncio.create_task(_watch(b, st, p["interval_s"], p["max_s"]))
            b.hold_watch = st
            ctx.emit(title_plain=f"Watching the pair: holds {', '.join(p['expect_holds'])} on whichever BMC is in charge, every {p['interval_s']:g} s", result="watch started", frm="operator", to="bmc-pair",
                     kind="process", ref="holdwatch:start", plain="From now on the bench asks the BMC in charge, about every second, which safety holds are open, and keeps a copy of its ledger.")
            return {"mode": "start"}
        st = getattr(b, "hold_watch", None)
        if not st: raise RuntimeError("no hold watch running: use scale/hold-watch mode=start first")
        st["stop"] = True
        try: await asyncio.wait_for(st["task"], 30)
        except Exception: pass
        s = summarise(st["samples"], st["expect"])
        cc = st["copy_check"] or {}
        out = {"mode": "check", **s, "both_active_polls": sum(1 for x in st["samples"] if x["both_active"]), "takeover_seen": bool(st["copy_check"]),
               "old_entries": cc.get("old_entries"), "missing_entries": len(cc.get("missing", [])) if cc else None, "copy_read": cc.get("copy_read")}
        ctx.emit(title_plain=f"Hold watch: {s['polls_with_active']} polls with a BMC in charge, {s['gap_polls']} without the hold; no BMC in charge for at most {s['longest_no_active_s']} s",
                 result=(f"BMC {cc['new']}'s copy holds {cc['old_entries'] - len(cc['missing'])} of {cc['old_entries']} entries BMC {cc['old']} had" if cc else "no takeover seen"),
                 frm="bmc-pair", to="operator", kind="result", ref="holdwatch:check", status="ok" if s["gap_polls"] == 0 and cc and not cc["missing"] else "fail",
                 plain="Whenever one BMC was in charge, it had the safety hold open; and the BMC that took over had every evidence entry the old one had written.")
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        if o["mode"] == "start": return [Assertion("the watch started", True, "")]
        return [Assertion("the watch saw a takeover (two different BMCs in charge)", o["takeover_seen"] and len(o["instances_seen_active"]) >= 2, f"in charge: {o['instances_seen_active']}"),
                Assertion("the hold was open on the BMC in charge at every poll", o["polls_with_active"] > 0 and o["gap_polls"] == 0, f"{o['gap_polls']} of {o['polls_with_active']} polls without the hold (first at {o['first_gap_t']} s)"),
                Assertion(f"no time without a BMC in charge longer than {p['max_no_active_s']:g} s", o["longest_no_active_s"] <= p["max_no_active_s"], f"longest {o['longest_no_active_s']} s"),
                Assertion("no ledger entry lost: the new BMC's copy has every entry the old one had", o["copy_read"] is True and o["missing_entries"] == 0 and (o["old_entries"] or 0) > 0, f"{o['missing_entries']} of {o['old_entries']} missing"),
                Assertion("never two BMCs in charge at once", o["both_active_polls"] == 0, f"{o['both_active_polls']} polls")]
