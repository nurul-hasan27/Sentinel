"""fault/cut-lane — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("cut_lane", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Lane: cut = False


def bench(): return SimpleNamespace(accel=SimpleNamespace(lanes={"serial-a": Lane(), "serial-b": Lane()}))


def test_cuts_only_the_named_lane_and_says_so():
    b = bench()
    ctx, em, a = run(b, {"lane": "serial-a"})
    assert b.accel.lanes["serial-a"].cut and not b.accel.lanes["serial-b"].cut and all(x.ok for x in a)
    assert em[0]["status"] == "fail" and "serial-a" in em[0]["title_plain"]


def test_unknown_lane_is_an_error_not_a_silent_pass():
    import pytest
    with pytest.raises(RuntimeError):
        run(bench(), {"lane": "usb"})
