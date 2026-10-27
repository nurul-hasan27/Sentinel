"""scale/peer-leak - unit test with a fake pair: the leak report is sent to the chosen BMC, the answer is read, the hold list is read, the copy is waited for."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_peer_leak", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

REPLY = '(ssssti) "isolate-and-power-off" "leak-critical" "Leak detector \\"rack-a\\" reports water" "leak-critical" 12 2'


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeSat:
    def __init__(self, reply=REPLY, holds='as 1 "leak-critical"'): self.reply, self.holds, self.cmds = reply, holds, []
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        return (0, self.holds if " Holds " in cmd else self.reply)


def run(monkeypatch, sat=None, pair=True, copy_after=0, **params):
    sat = sat or FakeSat()
    async def peer_state(n, timeout_s=2.0): return {"ledger_size": 5, "copy_size": 5 if copy_after is not None else 1}
    monkeypatch.setattr(blockmod, "peer_state", peer_state)
    b = SimpleNamespace(satellites={1: sat}, **({"pair": {"active": 1, "passive": 2}} if pair else {}))
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"instance": 1, "name": "rack-a", "level": "critical", "state": "asserted", "wait_copied": True, "max_answer_s": 0, **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return sat, ctx, asyncio.run(blk.verify(ctx, p))


def test_the_report_is_sent_and_the_answer_and_holds_are_read(monkeypatch):
    sat, ctx, a = run(monkeypatch)
    assert "ReportFacility ssss leak rack-a critical asserted" in sat.cmds[0]
    assert ctx.outputs["rule"] == "leak-critical" and ctx.outputs["recommendation"] == "isolate-and-power-off" and ctx.outputs["holds"] == ["leak-critical"]
    assert all(x.ok for x in a)


def test_a_slow_answer_fails_the_time_check(monkeypatch):
    clock = {"t": 0.0}
    def mono():
        clock["t"] += 4.0; return clock["t"]
    monkeypatch.setattr(blockmod.time, "monotonic", mono)
    sat, ctx, a = run(monkeypatch, max_answer_s=3)
    assert ctx.outputs["answer_s"] >= 4
    assert any((not x.ok) and "within" in x.name for x in a)


def test_a_critical_leak_without_a_hold_fails(monkeypatch):
    sat, ctx, a = run(monkeypatch, sat=FakeSat(holds="as 0"))
    assert any((not x.ok) and "hold" in x.name for x in a)


def test_the_partner_copy_is_not_waited_for_on_the_passive_bmc(monkeypatch):
    b = SimpleNamespace(satellites={2: FakeSat()}, pair={"active": 1, "passive": 2})
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"instance": 2, "name": "rack-b", "level": "critical", "state": "asserted", "wait_copied": True, "max_answer_s": 0}
    out = asyncio.run(blockmod.Impl().run(ctx, p))
    assert out["copied_s"] is None


def test_a_failing_call_is_an_error_not_a_result(monkeypatch):
    class Bad(FakeSat):
        async def ssh(self, cmd): return 1, "Failed to call method"
    try:
        run(monkeypatch, sat=Bad())
        assert False, "expected RuntimeError"
    except RuntimeError as e:
        assert "failed" in str(e)
