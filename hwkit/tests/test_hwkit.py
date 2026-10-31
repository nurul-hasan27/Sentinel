"""Tests for the hardware kit's refusal rules (P09 Stage C). No BMC needed."""
import argparse, importlib.util, pathlib
spec = importlib.util.spec_from_file_location("hwkit", pathlib.Path(__file__).resolve().parent.parent / "sentinel_hwkit.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)

def args(**k):
    d = dict(dry_run=False, board=None, operator=None, serial=None); d.update(k); return argparse.Namespace(**d)

def test_no_claim_without_board_operator_serial():
    assert hw.hardware_claim(args(board="X"), [], False) is None
    assert hw.hardware_claim(args(board="X", operator="N"), [], False) is None

def test_no_claim_in_dry_run_or_on_loopback_or_with_emulator_sign():
    full = dict(board="X", operator="N", serial="1")
    assert hw.hardware_claim(args(dry_run=True, **full), [], False) is None
    assert hw.hardware_claim(args(**full), [], True) is None
    assert hw.hardware_claim(args(**full), ["qemu"], False) is None

def test_claim_wording_says_claimed_not_proven():
    c = hw.hardware_claim(args(board="X", operator="N", serial="1"), [], False)
    assert c and "claimed by the operator" in c["wording"] and "not proven" in c["wording"]

def test_stamp_labels_dry_run_and_unverified():
    assert hw.stamp({}, args(dry_run=True))["kind"] == "emulator-dry-run"
    r = hw.stamp({}, args())
    assert r["kind"] == "unverified-target" and "NOT A HARDWARE RESULT" in r["banner"]

def test_report_never_shows_skipped_as_pass(tmp_path):
    (tmp_path / "step-redfish-validate.json").write_text('{"step":"redfish-validate","status":"SKIPPED","ok":false}')
    (tmp_path / "step-power-diff.json").write_text('{"step":"power-diff","status":"NOT AVAILABLE","ok":false}')
    res = hw.write_report(tmp_path, args(dry_run=True))
    text = (tmp_path / "REPORT.md").read_text()
    assert "| SKIPPED |" in text and "| NOT AVAILABLE |" in text and "PASS" not in text.split("Rule:")[0].split("| Step")[1]
    assert res["kind"] == "emulator-dry-run" and res["hardware_claim"] is None
