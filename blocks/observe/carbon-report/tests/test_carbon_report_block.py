import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("observe_carbon_report", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, **p):
    ctx = SimpleNamespace(bench=bench, emit=Events(), outputs={})
    p = {"region": "GB-2024", "energy_joules": -1, **p}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_energy_from_the_last_metrics_read_is_used():
    ctx, a = run(SimpleNamespace(last_metrics={"energy_joules": 7_200_000.0}))
    assert ctx.outputs["energy_kwh"] == 2.0 and ctx.outputs["g_co2e"] == 250 and all(x.ok for x in a)


def test_an_explicit_number_wins_and_a_missing_one_is_an_error():
    ctx, a = run(SimpleNamespace(), energy_joules=3_600_000)
    assert ctx.outputs["g_co2e"] == 125
    try:
        run(SimpleNamespace()); assert False
    except RuntimeError as e:
        assert "no energy figure" in str(e)
