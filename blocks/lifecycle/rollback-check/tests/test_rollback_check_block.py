"""lifecycle/rollback-check — unit test with a fake bench (the live proof is stories E20b, E22b, E23)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_rollback_check", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)


class Bench:
    def __init__(self, entries, holds):
        self.devices = {"a": SimpleNamespace(banks=SimpleNamespace(version="1.0.0", active="A"))}; self.accel = None
        self._entries, self._holds = entries, holds
    async def ledger_lines(self): return [json.dumps(e) for e in self._entries]
    async def coord_call(self, method, *a): return [self._holds]


def run(entries, holds, **p):
    params = {"expect": "confirmed", "expect_version": "", "expect_hold": "", "wait_s": 1, **p}
    ctx = SimpleNamespace(bench=Bench(entries, holds), emit=lambda **k: None, outputs={})
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, params)); return ctx.outputs, asyncio.run(blk.verify(ctx, params))


def e(i, t, **b): return {"index": i, "type": t, "body": b}


def test_confirmed_after_a_healthy_window():
    o, a = run([e(1, "update_confirmed", version="1.1.0", window_s=30)], [], expect="confirmed")
    assert o["outcome"] == "confirmed" and o["window_s"] == 30 and all(x.ok for x in a)


def test_rolled_back_with_the_hold_and_the_old_version():
    o, a = run([e(1, "update_rolled_back", to="1.0.0")], ["update-rolled-back"], expect="rolled_back", expect_version="1.0.0", expect_hold="update-rolled-back")
    assert o["outcome"] == "rolled_back" and all(x.ok for x in a)


def test_nothing_settled_is_a_timeout_and_fails_the_check():
    o, a = run([], [], expect="confirmed")
    assert o["outcome"] == "timeout" and not all(x.ok for x in a)
