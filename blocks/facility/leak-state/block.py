"""facility/leak-state — check the Coordinator's graded response. Plain English: read the duty log after the alarm.
README: blocks/facility/leak-state/README.md"""
import asyncio, json, time
from sentinel.sdk import Assertion, Block

KINDS = ("facility_received", "verdict", "actuation", "hold_set", "hold_released", "escalation")


def summarise(lines: list[dict], start: int, name: str, state: str) -> dict:
    """Pure function over parsed ledger entries: the facility response to the LAST report (after `start`) about `name` in `state`."""
    recv = [e for e in lines if e["index"] >= start and e["type"] == "facility_received" and e["body"].get("state") == state and (not name or e["body"].get("name") == name)]
    out = {"found": False, "grade": None, "rule": None, "recommendation": None, "steps": [], "hold": None, "released": None, "escalated": False, "indexes": [], "complete": False}
    if not recv:
        return out
    r = recv[-1]
    # entries that belong to this report: everything until the next facility_received
    nxt = min((e["index"] for e in lines if e["type"] == "facility_received" and e["index"] > r["index"]), default=10 ** 9)
    mine = [e for e in lines if r["index"] <= e["index"] < nxt]
    out["found"] = True; out["indexes"] = [e["index"] for e in mine]
    for e in mine:
        b = e["body"]
        if e["type"] == "verdict" and b.get("kind") == "facility":
            out.update(grade=b["grade"], rule=b["rule"], recommendation=b["recommendation"], text=b["text"])
        elif e["type"] == "actuation":
            out["steps"].append(f"{b['step']}:{'ok' if b['ok'] else 'FAILED'}")
        elif e["type"] == "hold_set":
            out["hold"] = b["hold"]
        elif e["type"] == "hold_released":
            out["released"] = b["hold"]
        elif e["type"] == "escalation":
            out["escalated"] = True
    out["complete"] = out["rule"] is not None
    return out


async def redfish_detector_state(b, name: str, want: str, wait_s: int = 12):
    """GET the LeakDetector resource through the (unmerged) bmcweb LeakDetection routes. Returns (state or None, note)."""
    t0 = time.monotonic(); note = "not asked"
    while time.monotonic() - t0 < wait_s:
        try:
            col = await b.redfish.get("/redfish/v1/Chassis")
            members = [m["@odata.id"] for m in col["body"].get("Members", [])]
            chassis = [m for m in members if "leak" in m.lower()] or members
            note = f"no LeakDetector '{name}' found under {chassis}"
            for ch in chassis:
                r = await b.redfish.get(f"{ch}/ThermalSubsystem/LeakDetection/LeakDetectors/{name}")
                if r["status"] == 200:
                    st = r["body"].get("DetectorState")
                    note = f"{ch}: DetectorState {st}"
                    if st == want: return st, note
                    break
                note = f"GET {ch}/ThermalSubsystem/LeakDetection/LeakDetectors/{name} -> HTTP {r['status']}"
        except Exception as e:
            note = f"Redfish read failed: {e}"
        await asyncio.sleep(1.5)
    return (st if "st" in dir() else None), note


class Impl(Block):
    async def setup(self, ctx, p):
        b = ctx.bench
        lines = await b.ledger_lines()                          # only entries written after this block began count
        b._leak_start = json.loads(lines[-1])["index"] + 1 if lines else 0

    async def run(self, ctx, p):
        b = ctx.bench
        start = getattr(b, "_leak_start", 0)
        want_steps = 2 if (p["expect_valve"] == "closed" or p["expect_power_off_requested"]) else 0
        t0 = time.monotonic(); lines, s = [], {}
        while time.monotonic() - t0 < p["wait_s"]:
            lines = [json.loads(l) for l in await b.ledger_lines()]
            s = summarise(lines, start, p["name"], p["state"])
            if s["complete"] and len(s["steps"]) >= want_steps:
                await asyncio.sleep(0.7)
                lines = [json.loads(l) for l in await b.ledger_lines()]; s = summarise(lines, start, p["name"], p["state"])
                break
            await asyncio.sleep(1)
        seen = b.__dict__.setdefault("_coord_seen", set())
        for e in lines:
            if e["index"] in s.get("indexes", []) and ("f", e["index"]) not in seen and e["type"] in KINDS:
                seen.add(("f", e["index"])); body = e["body"]
                title, res, status = {
                    "facility_received": ("The Coordinator received a facility report", f"{body.get('kind')} {body.get('name')} {body.get('level')} {body.get('state')}", "ok"),
                    "verdict": (f"Coordinator graded it {body.get('grade')}: {body.get('recommendation')}", body.get("text", ""), "ok"),
                    "actuation": (f"Step {body.get('step')}: {('request delivered' if body.get('step') == 'request_power_off' else 'done') if body.get('ok') else 'FAILED'}", body.get("detail", ""), "ok" if body.get("ok") else "fail"),
                    "hold_set": (f"Hold set: {body.get('hold')}", body.get("text", ""), "ok"),
                    "hold_released": (f"Hold released: {body.get('hold')}", f"by {body.get('by')}", "ok"),
                    "escalation": ("A safety step failed: a person must act", body.get("text", ""), "fail")}[e["type"]]
                b.ssh_event(f"facility:{e['index']}", title, res, plain=res, eng=f"ledger entry {e['index']} ({e['type']}), hash {e['hash'][:16]}", status=status, frm="coord", to="ledger",
                            plane="facility", block="facility/leak-state", kind="decision" if e["type"] == "verdict" else "result", corr={"ledger_index": e["index"], "ledger_hash": e["hash"][:16]}, raw=e)
        cdu = getattr(b, "cdu", None)
        valve = cdu.cdu.valve_setpoint if cdu else None
        if cdu and p["expect_valve"]:
            b.sink({"probe": "emulator", "ref": f"cdu:readback:{int(time.time() * 1000)}", "text": f"cdu valve read-back {valve}", "raw": {"valve_setpoint": valve, "simulator": True},
                    "event": {"plane": "facility", "block_id": "facility/leak-state", "from": "cdu-sim", "to": "operator", "kind": "result", "title_plain": f"Cooling unit says its valve is {'closed' if valve == 0 else 'open'} (simulator)",
                              "result": f"valve {valve} % open", "status": "ok", "source": {"probe": "emulator", "ref": "cdu:readback"}, "plain": "We asked the pretend cooling unit itself, not the Coordinator, whether the valve moved."}})
        rf_state, rf_note = (None, "not asked")
        if p["expect_detector_state"]:
            rf_state, rf_note = await redfish_detector_state(b, p["name"], p["expect_detector_state"])
        return {"redfish_detector_state": rf_state, "redfish_note": rf_note, "grade": s.get("grade"), "rule": s.get("rule"), "recommendation": s.get("recommendation"), "steps": s.get("steps", []), "hold": s.get("hold"),
                "released": s.get("released"), "valve_setpoint": valve, "escalated": s.get("escalated", False), "ledger_indexes": s.get("indexes", []), "found": s.get("found", False)}

    async def verify(self, ctx, p):
        o, a = ctx.outputs, []
        a.append(Assertion("the Coordinator received and judged the report", o["found"] and o["rule"] is not None, f"found={o['found']} rule={o['rule']}"))
        if p["expect_grade"] >= 0: a.append(Assertion("grade", o["grade"] == p["expect_grade"], f"got {o['grade']}, wanted {p['expect_grade']}"))
        if p["expect_rule"]: a.append(Assertion("rule", o["rule"] == p["expect_rule"], f"got {o['rule']!r}, wanted {p['expect_rule']!r}"))
        if p["expect_valve"]:
            want = 0 if p["expect_valve"] == "closed" else 100
            a.append(Assertion(f"valve is {p['expect_valve']} (read back from the simulator)", o["valve_setpoint"] == want, f"valve at {o['valve_setpoint']} %"))
            if p["expect_valve"] == "closed":
                a.append(Assertion("valve close step was recorded ok", "close_valve:ok" in o["steps"], f"steps {o['steps']}"))
        if p["expect_hold"]: a.append(Assertion("hold set", o["hold"] == p["expect_hold"], f"got {o['hold']!r}, wanted {p['expect_hold']!r}"))
        if p["expect_no_hold"]: a.append(Assertion("no hold", o["hold"] is None, f"unexpected hold {o['hold']!r}"))
        if p["expect_power_off_requested"]:
            a.append(Assertion("chassis power-off was requested", "request_power_off:ok" in o["steps"], f"steps {o['steps']}"))
        if p["expect_hold"] and p["expect_valve"] == "closed" and p["expect_power_off_requested"]:
            order = [s.split(":")[0] for s in o["steps"]]
            a.append(Assertion("order: valve before power-off", order[:2] == ["close_valve", "request_power_off"], f"steps {order}"))
        if p["expect_detector_state"]:
            a.append(Assertion("Redfish LeakDetector shows the state (prototype route)", o["redfish_detector_state"] == p["expect_detector_state"], o["redfish_note"]))
        if p["expect_released"]: a.append(Assertion("hold released by the rule", o["released"] == p["expect_released"], f"released {o['released']!r}"))
        return a
