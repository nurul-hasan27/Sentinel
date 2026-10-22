"""core/coordinator-decision — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("coordinator_decision", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


import json


def rec(i, typ, body): return json.dumps({"index": i, "type": typ, "body": body, "hash": "ab" * 32})


class Bench:
    def __init__(self, ledger, holds=()):
        self.ledger, self.holds, self.calls, self.events = ledger, list(holds), [], []
        self.sent_records = {77: ("hbm_uncorrectable", b"x")}
    async def ledger_lines(self): return self.ledger
    async def coord_call(self, method, sig="", *args):
        self.calls.append((method, args))
        if method == "Decide": return [["defer" if self.holds else "allow", "r", "t", 9]]
        if method == "PublicKey": return ["ab" * 32]
        if method == "Holds": return [self.holds]
        if method == "ReleaseHold": return [[True, "ok", "released by 2 approvers", 9]]
        return [True]
    async def ssh(self, cmd): return 0, "1700000000\n"
    def ssh_event(self, *a, **k): self.events.append((a, k))


def params(**k):
    p = {"expect_recommendation": "", "expect_hold": "", "expect_no_hold": False, "expect_holds_now": "", "expect_closed": "", "action": "", "expect_verdict": "",
         "release_hold": "", "released_by": "operator", "wait_s": 2}
    p.update(k); return p


FATAL = [rec(0, "cper_received", {"record_id": 77}), rec(1, "verdict", {"about": 0, "recommendation": "drain", "rule": "fatal-gpu-memory", "text": "t"}),
         rec(2, "hold_set", {"about": 0, "hold": "drain-recommended", "text": "h"})]


def test_verdict_and_hold_found_and_asserted():
    ctx, em, a = run(Bench(FATAL), params(expect_recommendation="drain", expect_hold="drain-recommended"))
    assert ctx.outputs["recommendation"] == "drain" and ctx.outputs["hold"] == "drain-recommended" and all(x.ok for x in a)


def test_a_resent_report_must_get_its_own_verdict_and_still_one_hold():
    dup = FATAL + [rec(3, "cper_received", {"record_id": 77}), rec(4, "verdict", {"about": 3, "recommendation": "drain", "rule": "fatal-gpu-memory", "text": "t"})]
    ctx, em, a = run(Bench(dup), params(expect_recommendation="drain", expect_hold="drain-recommended"))
    assert ctx.outputs["received_count"] == 2 and ctx.outputs["verdict_count"] == 2 and all(x.ok for x in a)
    missing = FATAL + [rec(3, "cper_received", {"record_id": 77})]
    ctx, em, a = run(Bench(missing), params(expect_recommendation="drain", wait_s=1))
    assert not all(x.ok for x in a)


def test_release_happens_before_the_decision_and_decision_is_asserted():
    b = Bench(FATAL)
    ctx, em, a = run(b, params(release_hold="drain-recommended", action="firmware.activate", expect_verdict="allow"))
    assert [c[0] for c in b.calls if c[0] != "PublicKey"][:2] == ["ReleaseHold", "Decide"] and all(x.ok for x in a)


def test_no_hold_expectation():
    corrected = [rec(0, "cper_received", {"record_id": 77}), rec(1, "verdict", {"about": 0, "recommendation": "log-only", "rule": "corrected-once", "text": "t"})]
    ctx, em, a = run(Bench(corrected), params(expect_recommendation="log-only", expect_no_hold=True))
    assert all(x.ok for x in a)


def test_expect_closed_checks_the_hold_is_really_gone():
    class Releasing(Bench):
        async def coord_call(self, method, sig="", *args):
            if method == "ReleaseHold": self.holds = [h for h in self.holds if h != args[0]]
            return await super().coord_call(method, sig, *args)
    ctx, em, a = run(Releasing(FATAL, ["drain-recommended"]), params(release_hold="drain-recommended", expect_closed="drain-recommended"))
    assert all(x.ok for x in a) and any("closed" in x.name for x in a)
    ctx, em, a = run(Bench(FATAL, ["drain-recommended"]), params(release_hold="drain-recommended", expect_closed="drain-recommended"))      # the release had no effect
    assert not all(x.ok for x in a)
