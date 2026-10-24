"""lifecycle/update-path-probe — unit tests of the verdict logic without a BMC: 'blocked' demands that no firmware byte reached the device, 'reached' demands the opposite,
and an empty expectation only records. The live proof is stories E30a (every route) with the real device emulator."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_update_path_probe", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def verify(reached, expect):
    o = {"path": "item-dbus", "reached_device": reached, "device_events": ["update-start"] if reached else [], "ledger_types": [], "command_output": ""}
    return asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=o), {"expect": expect}))


def test_blocked_route_passes_only_when_no_byte_reached_the_device():
    assert all(a.ok for a in verify(False, "blocked"))
    assert not all(a.ok for a in verify(True, "blocked"))


def test_reached_expectation_is_the_mirror_image():
    assert all(a.ok for a in verify(True, "reached"))
    assert not all(a.ok for a in verify(False, "reached"))


def test_no_expectation_only_records_what_happened():
    assert len(verify(True, "")) == 1 and verify(True, "")[0].ok
