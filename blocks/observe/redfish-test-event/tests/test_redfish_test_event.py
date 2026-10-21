"""observe/redfish-test-event — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("redfish_test_event", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Bench:
    async def submit_test_event(self): return {"status": 200}


def _ev(title="The BMC pushed an event", result="sentinel TEST event (not a fault)", probe="redfish"):
    return {"title_plain": title, "result": result, "source": {"probe": probe}}


def test_event_seen_on_the_stream():
    ctx, em, a = run(Bench(), {"timeout_s": 2}, events=[_ev()])
    assert ctx.outputs["sse_received"] and ctx.outputs["post_status"] == 200 and all(x.ok for x in a)


def test_no_event_means_the_assertion_fails():
    ctx, em, a = run(Bench(), {"timeout_s": 1}, events=[_ev(probe="orchestrator")])
    assert not ctx.outputs["sse_received"] and not all(x.ok for x in a)
