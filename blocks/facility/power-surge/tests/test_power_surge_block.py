"""facility/power-surge - the analysis of the power series, and the block against a fake BMC ledger."""
import asyncio, importlib.util, json, sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "emulators"))
from power.power import PowerRack

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_power_surge", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def test_analysis_finds_the_over_budget_period_and_the_return():
    s = [(0, 600, 600, -1), (1, 900, 900, -1), (2, 1100, 1100, -1), (3, 1300, 1300, -1), (4, 1200, 1300, 950), (5, 950, 1300, 950), (6, 950, 1300, 950), (7, 950, 1300, 950)]
    a = blockmod.analyse(s, 1000, 0, 10)
    assert a["peak_w"] == 1300 and a["first_over_s"] == 2 and a["under_after_s"] == 3 and a["stays_under"] is True


def test_a_second_excursion_means_it_did_not_stay_under():
    s = [(0, 600, 0, 0), (1, 1100, 0, 0), (2, 900, 0, 0), (3, 1200, 0, 0), (4, 900, 0, 0)]
    assert blockmod.analyse(s, 1000, 0, 10)["stays_under"] is False


def test_never_going_over_is_reported_as_no_excursion():
    a = blockmod.analyse([(0, 600, 0, 0), (1, 700, 0, 0)], 1000, 0, 10)
    assert a["first_over_s"] is None and a["under_after_s"] is None and a["stays_under"] is True


def test_a_cap_that_never_works_is_never_under():
    a = blockmod.analyse([(0, 600, 0, 0), (1, 1300, 0, 0), (2, 1300, 0, 0)], 1000, 0, 10)
    assert a["first_over_s"] == 1 and a["under_after_s"] is None and a["stays_under"] is False


class Events(list):
    def __call__(self, **k): self.append(k)


def entries(ok=True, escalate=False):
    es = [{"type": "facility_received", "body": {"kind": "power", "name": "rack"}}, {"type": "verdict", "body": {"rule": "power-over-budget"}},
          {"type": "actuation", "body": {"step": "set_power_cap", "ok": ok, "rule": "power-over-budget"}}]
    if escalate: es.append({"type": "escalation", "body": {"failed_step": "set_power_cap"}})
    return "\n".join(json.dumps(e) for e in es)


class FakeBench:
    """The 'BMC' sets a cap the moment the model goes over budget, as the real Coordinator does (here: when the test thread calls reaction())."""
    def __init__(self, rack, tail): self.power = SimpleNamespace(rack=rack); self.tail = tail
    async def ssh(self, cmd): return 0, ("5\n" if cmd.startswith("wc") else self.tail)


def run(monkeypatch, cap_fail=False, tail=None, react=True):
    clock = {"t": 0.0}
    rack = PowerRack(clock=lambda: clock["t"])
    async def sleep(s):
        steps = max(1, int(s))
        for _ in range(steps):
            clock["t"] += s / steps
            rack._advance()
            if react and rack.power_w > rack.budget_w and rack.cap_w is None and not cap_fail: rack.set_cap(950)
            if react and rack.demand_w() < 700 and rack.cap_w is not None: rack.set_cap(None)
    monkeypatch.setattr(blockmod.asyncio, "sleep", sleep)
    b = FakeBench(rack, tail if tail is not None else entries(ok=not cap_fail, escalate=cap_fail))
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"load_pct": 130, "ramp_s": 2, "observe_s": 70, "cap_fail": cap_fail, "release": True, "back_to_pct": 60, "release_wait_s": 90, "max_under_s": 10, "stay_under_s": 60}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_a_handled_surge_passes_every_check(monkeypatch):
    ctx, a = run(monkeypatch)
    assert ctx.outputs["cap_w"] == 950 and ctx.outputs["cap_step_ok"] and ctx.outputs["cap_removed_s"] is not None, ctx.outputs
    assert all(x.ok for x in a), [x.name for x in a if not x.ok]


def test_a_missing_ledger_chain_fails(monkeypatch):
    ctx, a = run(monkeypatch, tail="")
    assert any((not x.ok) and "ledger" in x.name for x in a)


def test_cap_fail_expects_a_recorded_failure_and_an_escalation(monkeypatch):
    ctx, a = run(monkeypatch, cap_fail=True)
    assert ctx.outputs["escalated"] and not ctx.outputs["cap_step_ok"] and all(x.ok for x in a), [x.name for x in a if not x.ok]


def test_a_bmc_that_does_nothing_fails_the_cap_checks(monkeypatch):
    ctx, a = run(monkeypatch, react=False)
    assert any((not x.ok) and "cap was set" in x.name for x in a) and any((not x.ok) and "within" in x.name for x in a)
