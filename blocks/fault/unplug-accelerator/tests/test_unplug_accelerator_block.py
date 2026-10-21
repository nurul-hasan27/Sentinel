"""fault/unplug-accelerator — unit test against a fake bench (the live proof is the flagship story)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("unplug_accelerator", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def test_unplug_stops_the_accelerator_and_says_so():
    b = SimpleNamespace(accel=object())
    async def stop(): b.accel = None
    b.stop_accelerator = stop
    em = Events(); ctx = SimpleNamespace(bench=b, emit=em, outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, {}))
    assert ctx.outputs["unplugged"] is True and all(a.ok for a in asyncio.run(blk.verify(ctx, {}))) and "unplugged" in em[0]["title_plain"]
