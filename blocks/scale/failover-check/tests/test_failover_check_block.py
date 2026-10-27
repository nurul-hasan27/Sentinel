"""scale/failover-check - unit test with a fake pair: takeover timing, hold check, split-brain demotion."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_failover_check", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeSat:
    def __init__(self, stopped_at=None, holds='as 1 "leak-critical"'): self.stopped_at, self.holds, self.resumed = stopped_at, holds, False
    async def ssh(self, cmd):
        if " Holds " in cmd: return 0, self.holds
        return 0, "1\n1\n"
    async def resume(self): self.resumed = True


def run(monkeypatch, states, old_states=None, holds='as 1 "leak-critical"', stopped=True, **params):
    t = {"n": 0}
    seq = list(states)
    old_seq = list(old_states or [])
    async def peer_state(n, timeout_s=2.0):
        if n == 2:
            return seq.pop(0) if len(seq) > 1 else seq[0]
        return old_seq.pop(0) if len(old_seq) > 1 else (old_seq[0] if old_seq else None)
    async def sleep(s): pass
    clock = {"t": 1000.0}
    def mono():
        clock["t"] += 0.5; return clock["t"]
    monkeypatch.setattr(blockmod, "peer_state", peer_state)
    monkeypatch.setattr(blockmod.asyncio, "sleep", sleep)
    monkeypatch.setattr(blockmod.time, "monotonic", mono)
    b = SimpleNamespace(pair={"active": 1, "passive": 2}, satellites={1: FakeSat(stopped_at=1000.0 if stopped else None), 2: FakeSat(holds=holds)})
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"max_takeover_s": 20, "expect_holds": ["leak-critical"], "resume_old": False, "max_demote_s": 10, "max_dual_active_s": 10, "watch_s": 90, **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return b, ctx, asyncio.run(blk.verify(ctx, p))


def st(role, imminent=False): return {"role": role, "imminent": imminent}


def test_takeover_with_the_hold_kept_passes(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive")] * 3 + [st("passive", True)] * 3 + [st("active")])
    assert ctx.outputs["takeover_s"] is not None and ctx.outputs["imminent_after_s"] < ctx.outputs["takeover_s"] and ctx.outputs["holds"] == ["leak-critical"]
    assert all(x.ok for x in a), [x.name for x in a if not x.ok]


def test_a_missing_hold_fails(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive", True), st("active")], holds="as 0")
    assert any((not x.ok) and "leak-critical" in x.name for x in a)


def test_no_takeover_within_the_watch_time_fails(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive")], watch_s=20)
    assert ctx.outputs["takeover_s"] is None and not all(x.ok for x in a)


def test_a_too_late_takeover_fails_the_time_check(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive", True)] * 60 + [st("active")], max_takeover_s=5)
    assert any((not x.ok) and "within 5" in x.name for x in a)


def test_the_old_bmc_that_steps_down_is_measured(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive", True), st("active")], old_states=[st("active"), st("passive")], resume_old=True)
    assert b.satellites[1].resumed and ctx.outputs["old_role_after"] == "passive" and ctx.outputs["demote_s"] is not None and all(x.ok for x in a), [x.name for x in a if not x.ok]


def test_an_old_bmc_that_never_steps_down_fails(monkeypatch):
    b, ctx, a = run(monkeypatch, [st("passive", True), st("active")], old_states=[st("active")], resume_old=True)
    assert ctx.outputs["demote_s"] is None and any((not x.ok) and "stepped down" in x.name for x in a)


def test_it_refuses_to_run_when_no_bmc_was_stopped(monkeypatch):
    try:
        run(monkeypatch, [st("passive")], stopped=False)
        assert False
    except RuntimeError as e:
        assert "not stopped" in str(e)
