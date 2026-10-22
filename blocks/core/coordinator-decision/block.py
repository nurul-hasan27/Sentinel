"""core/coordinator-decision — read the Coordinator's conclusion and ask for decisions. Plain English: ask the duty manager."""
import asyncio, json, time
from sentinel.sdk import Assertion, Block


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        want_id = max(b.sent_records) if getattr(b, "sent_records", None) else None
        out = {"recommendation": None, "rule": None, "hold": None, "verdict": None, "decision_rule": None, "ledger_index": None, "holds_now": [], "received_count": 0, "verdict_count": 0, "hold_count": 0}
        t0 = time.monotonic(); lines = []
        while time.monotonic() - t0 < p["wait_s"]:
            lines = [json.loads(l) for l in await b.ledger_lines()]
            recv = [e for e in lines if e["type"] == "cper_received" and e["body"].get("record_id") == want_id]
            if recv and all(any(e["type"] == "verdict" and e["body"].get("about") == r["index"] for e in lines) for r in recv):
                await asyncio.sleep(0.7)       # the hold entry is written right after the verdict; let it land
                lines = [json.loads(l) for l in await b.ledger_lines()]
                break
            await asyncio.sleep(1)
        recv = [e for e in lines if e["type"] == "cper_received" and e["body"].get("record_id") == want_id]
        if recv:
            # The device resends a report when the BMC acknowledges late (1 s timeout), so the same record can arrive twice: every copy
            # must get exactly one verdict, and the first copy sets the hold.
            r = recv[0]; out["received_count"] = len(recv); idx = {e["index"] for e in recv}
            out["verdict_count"] = sum(1 for e in lines if e["type"] == "verdict" and e["body"].get("about") in idx)
            out["hold_count"] = sum(1 for e in lines if e["type"] == "hold_set" and e["body"].get("about") in idx)
            seen = b.__dict__.setdefault("_coord_seen", set()); v = next((e for e in lines if e["type"] == "verdict" and e["body"].get("about") == r["index"]), None)
            h = next((e for e in lines if e["type"] == "hold_set" and e["body"].get("about") in idx), None)
            if v: out.update(recommendation=v["body"]["recommendation"], rule=v["body"]["rule"], ledger_index=v["index"])
            if v and ("v", v["index"]) not in seen:
                seen.add(("v", v["index"]))
                b.ssh_event(f"verdict:{v['index']}", f"Coordinator verdict: {v['body']['recommendation']}", v["body"]["text"],
                            plain=v["body"]["text"], eng=f"rule {v['body']['rule']}; ledger entries {r['index']} (received) -> {v['index']} (verdict)" + (f" -> {h['index']} (hold)" if h else ""),
                            frm="coord", to="ledger", block="core/coordinator-decision", corr={"cper_record_id": want_id, "ledger_index": v["index"], "ledger_hash": v["hash"][:16]}, raw=v)
            if h:
                out["hold"] = h["body"]["hold"]
            if h and ("h", h["index"]) not in seen:
                seen.add(("h", h["index"]))
                b.ssh_event(f"hold:{h['index']}", f"Hold set: {h['body']['hold']}", h["body"]["text"], plain="Some actions are now on hold until a person acknowledges.",
                            frm="coord", to="ledger", block="core/coordinator-decision", corr={"ledger_index": h["index"], "ledger_hash": h["hash"][:16]}, raw=h)
        if p["release_hold"]:
            from sentinel.lifecycle import common as LC
            rel = await LC.release_hold(b, p["release_hold"], "valid")
            b.ssh_event(f"release:{p['release_hold']}", f"Hold released: {p['release_hold']}", "by " + " and ".join(rel["approvers"]) if rel["released"] else f"refused: {rel['reason']}",
                        plain="Two different people, in the roles the roster asks for, signed the release." if rel["released"] else "The release was not accepted: " + rel["detail"],
                        frm="operator", to="coord", kind="process", block="core/coordinator-decision", raw={"released": rel["released"], "reason": rel["reason"], "approvers": rel["approvers"]})
            ok = rel["released"]
        if p["action"]:
            ctxj = json.dumps({"asked_by": "sentinel story", "run": ctx.run_dir.name})
            verdict, rule, text, idx = (await b.coord_call("Decide", "ss", p["action"], ctxj))[0]
            out.update(verdict=verdict, decision_rule=rule, ledger_index=idx)
            b.ssh_event(f"decide:{idx}", f"Coordinator: {p['action']} is {verdict.upper()}", text, plain=text, eng=f"Decide({p['action']}) -> {verdict} by rule {rule}; ledger entry {idx}",
                        status="ok", frm="operator", to="coord", kind="decision", block="core/coordinator-decision", corr={"ledger_index": idx}, raw={"action": p["action"], "verdict": verdict, "rule": rule})
        out["holds_now"] = (await b.coord_call("Holds"))[0]
        return out

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        if p["expect_recommendation"]:
            a.append(Assertion("every received copy of the report got exactly one verdict", o["received_count"] >= 1 and o["verdict_count"] == o["received_count"], f"received={o['received_count']} verdicts={o['verdict_count']}"))
        if p["expect_recommendation"]: a.append(Assertion("recommendation", o["recommendation"] == p["expect_recommendation"], f"got {o['recommendation']!r}, wanted {p['expect_recommendation']!r}"))
        if p["expect_hold"]: a.append(Assertion("hold set", o["hold"] == p["expect_hold"], f"got {o['hold']!r}, wanted {p['expect_hold']!r}"))
        if p["expect_closed"]: a.append(Assertion(f"hold '{p['expect_closed']}' is closed", p["expect_closed"] not in o["holds_now"], f"open holds: {o['holds_now']}"))
        if p["expect_holds_now"]: a.append(Assertion("hold is still open", p["expect_holds_now"] in o["holds_now"], f"open holds: {o['holds_now']}"))
        if p["expect_no_hold"]: a.append(Assertion("no hold", o["hold"] is None, f"unexpected hold {o['hold']!r}"))
        if p["expect_verdict"]: a.append(Assertion("verdict", o["verdict"] == p["expect_verdict"], f"got {o['verdict']!r}, wanted {p['expect_verdict']!r}"))
        return a
