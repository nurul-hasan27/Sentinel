"""observe/metrics-vs-redfish - the comparison arithmetic and the verdicts (the live proof is story E40b)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("obs_mvr", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def test_tolerance_is_the_larger_of_percent_and_absolute():
    d, tol = blockmod.compare(955, 950, 5, 15)
    assert d == 5 and tol == 47.5
    d, tol = blockmod.compare(30, 20, 5, 15)
    assert tol == 15


def verdict(outputs, **params):
    p = {"chassis": "chassis", "tolerance_pct": 5, "abs_tol_w": 15, "expect_cap_w": 0, "wait_s": 5, **params}
    ctx = SimpleNamespace(outputs=outputs)
    return asyncio.run(blockmod.Impl().verify(ctx, p))


def test_agreeing_readings_pass_and_a_wrong_cap_fails():
    o = {"redfish_watts": 950.0, "metrics_watts": 948.0, "diff_w": 2.0, "tolerance_w": 47.4, "set_point_w": 950, "power_limit_mode": "Automatic"}
    assert all(x.ok for x in verdict(o, expect_cap_w=950))
    assert not all(x.ok for x in verdict({**o, "set_point_w": 900}, expect_cap_w=950))
    assert not all(x.ok for x in verdict({**o, "diff_w": 200.0}))
