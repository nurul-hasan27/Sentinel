"""fault/restore-lane — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("restore_lane", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Lane:
    def __init__(self): self.cut = True


class LM:
    def __init__(self): self.restored = []
    def restore(self, lane): self.restored.append(lane)


def test_restores_the_lane_and_tells_the_lane_manager():
    b = SimpleNamespace(accel=SimpleNamespace(lanes={"serial-b": Lane()}), lane_manager=LM())
    ctx, em, a = run(b, {"lane": "serial-b"})
    assert b.accel.lanes["serial-b"].cut is False and b.lane_manager.restored == ["serial-b"] and all(x.ok for x in a)
