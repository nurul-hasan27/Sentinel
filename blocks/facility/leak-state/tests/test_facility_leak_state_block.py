"""facility/leak-state — unit tests against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_leak_state", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, events=None):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=events or []), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    asyncio.run(blk.setup(ctx, params))
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


def entry(i, typ, body): return json.dumps({"index": i, "type": typ, "body": body, "hash": "ab" * 32, "prev": "00" * 32})

CRIT = [
    entry(5, "facility_received", {"kind": "leak", "name": "tray", "level": "critical", "state": "asserted"}),
    entry(6, "verdict", {"kind": "facility", "rule": "leak-critical", "grade": 2, "recommendation": "isolate-and-power-off", "text": "t", "about": 5}),
    entry(7, "actuation", {"step": "close_valve", "ok": True, "detail": "valve confirmed closed", "about": 5}),
    entry(8, "hold_set", {"hold": "leak-critical", "text": "x", "about": 5}),
    entry(9, "actuation", {"step": "request_power_off", "ok": True, "detail": "requested", "about": 5}),
]


class Bench:
    def __init__(self, lines, valve=0):
        self.lines, self.events = lines, []
        self.cdu = SimpleNamespace(cdu=SimpleNamespace(valve_setpoint=valve)) if valve is not None else None
    async def ledger_lines(self):
        self.n = getattr(self, "n", 0) + 1
        return [] if self.n == 1 else self.lines          # first call is the block's setup, before the response entries exist
    def ssh_event(self, *a, **k): self.events.append((a, k))
    def sink(self, rec): self.events.append(rec)


P = {"name": "tray", "state": "asserted", "expect_grade": 2, "expect_rule": "leak-critical", "expect_valve": "closed", "expect_hold": "leak-critical",
     "expect_no_hold": False, "expect_power_off_requested": True, "expect_released": "", "expect_detector_state": "", "wait_s": 1}


def test_summarise_picks_the_last_report_about_the_named_detector():
    s = blockmod.summarise([json.loads(l) for l in CRIT], 0, "tray", "asserted")
    assert s["grade"] == 2 and s["rule"] == "leak-critical" and s["hold"] == "leak-critical" and s["steps"] == ["close_valve:ok", "request_power_off:ok"]


def test_summarise_ignores_entries_from_before_the_block_started():
    assert blockmod.summarise([json.loads(l) for l in CRIT], 6, "tray", "asserted")["found"] is False


def test_full_critical_response_passes_every_check_and_every_entry_is_shown():
    b = Bench(CRIT, valve=0)
    ctx, _, a = run(b, P)
    assert all(x.ok for x in a), [x for x in a if not x.ok]
    assert sum(1 for e in b.events if isinstance(e, tuple)) == 5


def test_valve_still_open_in_the_simulator_fails_even_if_the_coordinator_said_ok():
    ctx, _, a = run(Bench(CRIT, valve=100), P)
    assert any(not x.ok and "valve" in x.name for x in a)


def test_wrong_order_of_steps_is_caught():
    swapped = [CRIT[0], CRIT[1], entry(7, "actuation", {"step": "request_power_off", "ok": True, "detail": "r", "about": 5}), CRIT[3], entry(9, "actuation", {"step": "close_valve", "ok": True, "detail": "v", "about": 5})]
    ctx, _, a = run(Bench(swapped, valve=0), P)
    assert any(not x.ok and "order" in x.name for x in a)


def test_failed_valve_step_is_shown_as_a_failure_and_escalated():
    lines = [CRIT[0], CRIT[1], entry(7, "actuation", {"step": "close_valve", "ok": False, "detail": "unreachable", "about": 5}),
             entry(8, "escalation", {"failed_step": "close_valve", "detail": "unreachable", "text": "a person must act", "about": 5}), CRIT[3], CRIT[4]]
    b = Bench(lines, valve=100)
    ctx, _, a = run(b, {**P, "expect_valve": "", "expect_power_off_requested": False, "expect_hold": ""})
    assert ctx.outputs["escalated"] is True and "close_valve:FAILED" in ctx.outputs["steps"]


def test_warning_grade_takes_no_steps_and_no_hold():
    lines = [entry(5, "facility_received", {"kind": "leak", "name": "drip_pan", "level": "warning", "state": "asserted"}),
             entry(6, "verdict", {"kind": "facility", "rule": "leak-warning", "grade": 1, "recommendation": "inspect", "text": "t", "about": 5})]
    ctx, _, a = run(Bench(lines, valve=100), {**P, "name": "drip_pan", "expect_grade": 1, "expect_rule": "leak-warning", "expect_valve": "open", "expect_hold": "", "expect_no_hold": True, "expect_power_off_requested": False})
    assert all(x.ok for x in a), [x for x in a if not x.ok]


def test_no_report_at_all_fails_after_waiting():
    ctx, _, a = run(Bench([]), {**P, "wait_s": 1})
    assert not a[0].ok


class Rf:
    def __init__(self, routes): self.routes = routes
    async def get(self, uri):
        return self.routes.get(uri, {"status": 404, "body": {}})


def test_redfish_detector_state_is_compared_when_asked():
    b = Bench(CRIT, valve=0)
    b.redfish = Rf({"/redfish/v1/Chassis": {"status": 200, "body": {"Members": [{"@odata.id": "/redfish/v1/Chassis/Sentinel_Rack_Leak_Detectors"}]}},
                    "/redfish/v1/Chassis/Sentinel_Rack_Leak_Detectors/ThermalSubsystem/LeakDetection/LeakDetectors/tray": {"status": 200, "body": {"DetectorState": "Critical"}}})
    ctx, _, a = run(b, {**P, "expect_detector_state": "Critical"})
    assert all(x.ok for x in a), [x for x in a if not x.ok]


def test_missing_redfish_route_is_reported_not_hidden(monkeypatch):
    b = Bench(CRIT, valve=0)
    b.redfish = Rf({"/redfish/v1/Chassis": {"status": 200, "body": {"Members": [{"@odata.id": "/redfish/v1/Chassis/chassis"}]}}})
    async def quick(b_, name, want, wait_s=1): return await real(b_, name, want, 0.1)
    real = blockmod.redfish_detector_state; monkeypatch.setattr(blockmod, "redfish_detector_state", quick)
    ctx, _, a = run(b, {**P, "expect_detector_state": "Critical"})
    bad = [x for x in a if not x.ok]
    assert len(bad) == 1 and "404" in bad[0].detail
