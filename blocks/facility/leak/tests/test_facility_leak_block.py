"""facility/leak — unit tests against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_leak", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, events=None):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=events or []), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    asyncio.run(blk.setup(ctx, params))
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


class Bench:
    GPIO_LINES = {"tray": "gpioV4", "manifold": "gpioV5", "drip_pan": "gpioV6"}
    def __init__(self): self.calls = []
    async def qmp_set_gpio(self, prop, value): self.calls.append((prop, value))


def test_each_location_drives_its_own_line():
    for loc, prop in Bench.GPIO_LINES.items():
        b = Bench(); ctx, _, a = run(b, {"location": loc, "action": "assert", "settle_s": 0})
        assert b.calls == [(prop, True)] and all(x.ok for x in a)


def test_clear_drives_the_line_back_down():
    b = Bench(); ctx, _, a = run(b, {"location": "tray", "action": "clear", "settle_s": 0})
    assert b.calls == [("gpioV4", False)] and ctx.outputs["line_state"] == 0 and all(x.ok for x in a)


def test_unknown_location_is_an_error():
    import pytest
    with pytest.raises(KeyError):
        run(Bench(), {"location": "roof", "action": "assert", "settle_s": 0})
