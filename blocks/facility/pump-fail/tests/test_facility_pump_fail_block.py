"""facility/pump-fail — unit tests against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_pump_fail", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, events=None):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=events or []), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    asyncio.run(blk.setup(ctx, params))
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


class Cdu:
    def __init__(self): self.pumps = {"1": "OK", "2": "OK"}
    def fail_pump(self, n): self.pumps[n] = "Critical"
    def restore_pump(self, n): self.pumps[n] = "OK"
    def flow_lpm(self): return 21.0 if "Critical" in self.pumps.values() else 42.0


def test_fail_then_restore():
    b = SimpleNamespace(cdu=SimpleNamespace(cdu=Cdu()))
    ctx, _, a = run(b, {"pump": "2", "mode": "fail"})
    assert ctx.outputs["pump_health"] == "Critical" and ctx.outputs["flow_lpm"] == 21.0 and all(x.ok for x in a)
    ctx, _, a = run(b, {"pump": "2", "mode": "restore"})
    assert ctx.outputs["pump_health"] == "OK" and all(x.ok for x in a)


def test_without_a_cooling_unit_it_says_what_to_do():
    import pytest
    with pytest.raises(RuntimeError, match="facility/cdu"):
        run(SimpleNamespace(), {"pump": "2", "mode": "fail"})
