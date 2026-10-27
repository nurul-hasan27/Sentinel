"""scale/rack-view - pure parts: the prefix is removed before comparing, volatile keys are ignored, and verify() demands what it says."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_rack_view", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def test_prefix_is_removed_everywhere():
    a = {"@odata.id": "/redfish/v1/Managers/AbCd_bmc", "Links": {"X": [{"@odata.id": "/redfish/v1/Chassis/AbCd_chassis"}]}}
    assert blockmod.strip_prefix(a, "AbCd") == {"@odata.id": "/redfish/v1/Managers/bmc", "Links": {"X": [{"@odata.id": "/redfish/v1/Chassis/chassis"}]}}


def test_volatile_keys_are_ignored_and_real_differences_are_named():
    a = {"Id": "bmc", "DateTime": "1", "FirmwareVersion": "1.0"}; b = {"Id": "bmc", "DateTime": "2", "FirmwareVersion": "2.0"}
    assert blockmod.differing_keys(a, b, {"DateTime"}) == ["FirmwareVersion"]


def verify(outputs, **p):
    params = {"expect_members": 0, "compare_direct": True, "max_fail_s": 90, "local_max_s": 10, **p}
    return asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=outputs), params))


def sat(status=200, equal=True, down=False, ms=100): return {"prefix": "x", "via_status": status, "via_ms": ms, "direct_status": 200, "equal": equal, "differing": [] if equal else ["Id"], "expected_down": down}


def test_a_healthy_rack_passes_and_a_difference_fails():
    ok = {"members": ["bmc"], "satellites": {"1": sat(), "2": sat()}, "all_equal": True, "unreachable_ok": True}
    assert all(a.ok for a in verify(ok, expect_members=2))
    bad = {**ok, "satellites": {"1": sat(equal=False)}, "all_equal": False}
    assert not all(a.ok for a in verify(bad))


def test_a_frozen_satellite_must_be_reported_not_answered():
    good = {"members": [], "satellites": {"2": sat(status="no answer (ReadTimeout)", down=True, ms=8000)}, "all_equal": True, "unreachable_ok": True, "local_ms": 2400, "local_ok": True}
    assert all(a.ok for a in verify(good, expect_unreachable="2", compare_direct=False))
    bad = {**good, "unreachable_ok": False}
    assert not all(a.ok for a in verify(bad, expect_unreachable="2", compare_direct=False))


def test_the_known_fragment_loss_of_the_aggregator_is_not_a_difference():
    direct = {"Oem": {"OpenBmc": {"@odata.id": "/redfish/v1/Managers/bmc#/Oem/OpenBmc", "X": 1}}, "@odata.id": "/redfish/v1/Managers/bmc"}
    via = {"Oem": {"OpenBmc": {"@odata.id": "/redfish/v1/Managers/AbCd_bmc", "X": 1}}, "@odata.id": "/redfish/v1/Managers/AbCd_bmc"}
    a, b = blockmod.drop_fragments(blockmod.strip_prefix(via, "AbCd")), blockmod.drop_fragments(direct)
    assert blockmod.differing_keys(a, b, set()) == []
    via["Oem"]["OpenBmc"]["X"] = 2
    assert blockmod.differing_keys(blockmod.drop_fragments(blockmod.strip_prefix(via, "AbCd")), b, set()) == ["Oem"]


def test_a_frozen_satellite_must_not_slow_the_main_bmcs_own_answers():
    out = {"members": [], "satellites": {"2": sat(status=502, down=True, ms=45000)}, "all_equal": True, "unreachable_ok": True, "local_ms": 30000, "local_ok": False}
    assert not all(a.ok for a in verify(out, expect_unreachable="2", compare_direct=False))
