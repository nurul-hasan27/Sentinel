"""observe/hold - waits as long as asked and says so."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("observe_hold", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def test_it_waits_and_reports_the_time():
    ctx = SimpleNamespace(emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, {"seconds": 1}))
    assert ctx.outputs["held_s"] >= 0.9 and len(ctx.emit) == 2
    assert all(a.ok for a in asyncio.run(blk.verify(ctx, {"seconds": 1})))
