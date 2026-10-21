"""observe/sensor-read — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("sensor_read", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Bench:
    def __init__(self, v): self.v = v
    async def read_metric(self, m): self.asked = m; return self.v


def test_numeric_value():
    b = Bench(123456.0)
    ctx, em, a = run(b, {"metric": "memory/free"})
    assert b.asked == "memory/free" and ctx.outputs["value"] == 123456.0 and all(x.ok for x in a)


def test_non_numeric_value_fails():
    ctx, em, a = run(Bench("n/a"), {"metric": "cpu/total"})
    assert not all(x.ok for x in a)
