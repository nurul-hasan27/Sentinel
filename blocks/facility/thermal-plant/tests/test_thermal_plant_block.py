"""facility/thermal-plant — unit test with a fake bench holding a real service object."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_thermal_plant", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "emulators"))
from thermal.plant import ThermalPlant
from thermal.host import HostEmu


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeService:
    def __init__(self): self.plant = ThermalPlant(); self.hostemu = HostEmu(self.plant)
    def state(self): return {"plant": self.plant.snapshot(), "host": self.hostemu.snapshot()}


class FakeBench:
    def __init__(self): self.thermal = FakeService(); self.started = None
    def start_thermal(self, on_bmc_loss="stop", port=8072): self.started = (on_bmc_loss, port)


def run(bench, **params):
    p = {"action": "read", "board_on_bmc_loss": "stop", "port": 8072, "pumps_ok": 1.0, "max_temp_below": 0, "work_still_running": False, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_start_passes_the_board_setting_and_reports_a_model():
    b = FakeBench(); ctx, a = run(b, action="start", board_on_bmc_loss="hold")
    assert b.started == ("hold", 8072) and ctx.outputs["model"] is True and all(x.ok for x in a)


def test_bounds_are_checked_against_the_highest_temperature_and_the_host_work():
    b = FakeBench(); b.thermal.plant.max_temp_c = 75.0; b.thermal.hostemu.tripped_at = 3.0
    ctx, a = run(b, max_temp_below=70, work_still_running=True)
    assert not all(x.ok for x in a) and len([x for x in a if not x.ok]) == 2


def test_set_pumps_changes_the_model():
    b = FakeBench(); run(b, action="set-pumps", pumps_ok=0.5)
    assert b.thermal.plant.pumps_ok == 0.5
