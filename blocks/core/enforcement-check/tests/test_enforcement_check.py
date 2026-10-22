"""core/enforcement-check logic against a fake bench (the live proof is story E06)."""
import asyncio, json
from types import SimpleNamespace
import importlib.util
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("enf", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeBench:
    def __init__(self, status, verdict):
        self.status, self.verdict, self.events, self.lines = status, verdict, [], ['{"type":"x"}']
    async def ledger_lines(self):
        return self.lines
    async def redfish_post(self, uri, body):
        self.lines = self.lines + [json.dumps({"index": 1, "hash": "ab" * 32, "type": "decision", "body": {"action": "host.power_cycle", "verdict": self.verdict}})]
        return {"status": self.status, "text": "x"}
    def ssh_event(self, *a, **k): self.events.append((a, k))


def run(status, verdict, expect, b=None):
    b = b or FakeBench(status, verdict)
    ctx = SimpleNamespace(bench=b)
    blk = m.Impl(); out = asyncio.run(blk.run(ctx, {"expect": expect})); ctx.outputs = out
    return out, asyncio.run(blk.verify(ctx, {"expect": expect}))


def test_blocked_when_bmc_refuses_and_ledger_says_defer():
    out, a = run(503, "defer", "blocked")
    assert out["blocked"] and all(x.ok for x in a)


def test_failing_when_restart_was_accepted_but_blocked_was_expected():
    out, a = run(200, "allow", "blocked")
    assert not all(x.ok for x in a)


def test_allowed_after_release():
    out, a = run(200, "allow", "allowed")
    assert all(x.ok for x in a)


def test_a_404_while_the_state_manager_is_still_starting_is_asked_again_and_the_final_answer_counts():
    class Late(FakeBench):
        def __init__(self): super().__init__(503, "defer"); self.n = 0
        async def redfish_post(self, uri, body):
            self.n += 1
            if self.n < 3: return {"status": 404, "text": "not found"}
            return await super().redfish_post(uri, body)
    b = Late(); real = asyncio.sleep
    m.asyncio = SimpleNamespace(sleep=lambda s: real(0))
    try:
        out, a = run(0, "defer", "blocked", b)
    finally:
        m.asyncio = asyncio
    assert b.n == 3 and out["http_status"] == 503 and out["blocked"] and all(x.ok for x in a)
