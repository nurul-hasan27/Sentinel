"""lifecycle/dark-time — unit test of the arithmetic (the BMC polling is proven by story E23c)."""
import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_dark_time", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)


def ev(kind, t, **kw): return {"kind": kind, "t": t, **kw}


def test_one_step_window_runs_from_the_first_byte_to_ready():
    o = m.device_times([ev("update-start", 100.0), ev("staged", 106.0), ev("reboot", 106.4), ev("ready", 109.4, dark_measured_s=3.0)])
    assert o == {"kind": "one-step", "transfer_s": 6.0, "window_s": 9.4, "device_dark_s": 3.0}


def test_staged_window_is_only_the_reset():
    o = m.device_times([ev("update-start", 100.0), ev("staged", 106.0), ev("waiting-for-reset", 106.1), ev("reboot", 200.0), ev("ready", 203.1, dark_measured_s=3.0)])
    assert o["kind"] == "staged" and o["window_s"] == 3.1 and o["transfer_s"] == 6.0 and o["device_dark_s"] == 3.0
