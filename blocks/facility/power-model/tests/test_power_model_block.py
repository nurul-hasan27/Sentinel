"""facility/power-model - unit test with the real model on a loopback port."""
import asyncio, importlib.util, sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "emulators"))
from power.power import PowerRack, PowerServer

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_power_model", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self): self.srv = None
    def start_power(self, budget_w, load_pct, port):
        self.srv = PowerServer(PowerRack(budget_w=budget_w, load_pct=load_pct), host="127.0.0.1", port=0).start(); return self.srv


def test_the_model_is_started_with_the_budget_and_a_starting_load():
    b = FakeBench(); ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    p = {"budget_w": 1200, "load_pct": 50, "port": 8072}
    try:
        blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); a = asyncio.run(blk.verify(ctx, p))
        assert ctx.outputs["budget_w"] == 1200 and ctx.outputs["power_w"] == 600 and ctx.outputs["cap_w"] is None and all(x.ok for x in a)
    finally:
        b.srv.stop()
