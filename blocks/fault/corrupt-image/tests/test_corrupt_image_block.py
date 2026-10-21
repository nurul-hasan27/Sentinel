"""fault/corrupt-image — unit test with a fake device."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("fault_corrupt_image", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)


class Dev:
    def __init__(self):
        self.calls = []
        self.banks = SimpleNamespace(active="A", pending=None, version="1.0.0", other=lambda: "B")
    def corrupt_in_flight(self, off): self.calls.append(("flip", off))
    def corrupt_bank(self, which): self.calls.append(("bank", which))
    def cut_power_after(self, n, d): self.calls.append(("cut", n, d))


def run(where, **kw):
    dev = Dev(); emitted = []
    ctx = SimpleNamespace(bench=SimpleNamespace(devices={"a": dev}, accel=None), emit=lambda **k: emitted.append(k), outputs={})
    p = {"where": where, "offset": 4000, "after_chunks": 10, "dark_s": 3.0, **kw}
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return dev, ctx, asyncio.run(blk.verify(ctx, p))


def test_each_form_calls_the_matching_device_hook():
    assert run("transfer", offset=1234)[0].calls == [("flip", 1234)]
    assert run("power-loss", after_chunks=5)[0].calls == [("cut", 5, 3.0)]
    assert run("spare-bank")[0].calls == [("bank", "inactive")]
    d, ctx, a = run("running-bank")
    assert d.calls == [("bank", "active")] and ctx.outputs["applied_to_bank"] == "A" and all(x.ok for x in a)
