"""Tests for /api/proof: the saved hardware-kit results and CVE triage rows reach the console unchanged.
Plain English: the Proof screens show only what is in evidence/P09, and a skipped kit step is never turned into a pass.
Links: orchestrator/sentinel/server.py (proof), console/src/screens/{Hwkit,Security}.tsx, docs/adr/0054-console-from-canvas.md"""
import csv
from pathlib import Path
from fastapi.testclient import TestClient
from sentinel.server import create_app

ROOT = Path(__file__).resolve().parents[2]


def get(tmp_path):
    runs = tmp_path / "runs"; runs.mkdir(); (tmp_path / "stories").mkdir()
    r = TestClient(create_app(runs_dir=runs, stories_dir=tmp_path / "stories")).get("/api/proof")
    assert r.status_code == 200
    return r.json()


def test_hwkit_dry_run_has_five_steps_and_no_hardware_claim(tmp_path):
    d = get(tmp_path)["hwkit"]["hwkit-dryrun"]
    assert d["result"]["kind"] == "emulator-dry-run"
    assert d["result"]["hardware_claim"] is None
    assert sorted(d["steps"]) == ["step-power-cycle", "step-power-diff", "step-preflight", "step-redfish-validate", "step-soak"]
    rv = d["steps"]["step-redfish-validate"]
    assert rv["status"] == "RAN" and rv["ok"] is False and rv["totals"]["pass"] == 7025 and rv["totals"]["fail"] == 4
    assert d["steps"]["step-power-diff"]["status"] == "COMPARED" and d["steps"]["step-power-diff"]["ok"] is True


def test_earlier_dry_run_is_kept_with_its_skips(tmp_path):
    d = get(tmp_path)["hwkit"]["hwkit-dryrun-earlier"]
    assert d["steps"]["step-redfish-validate"]["status"] == "SKIPPED"
    assert d["steps"]["step-power-diff"]["status"] == "NOT AVAILABLE"


def test_hwkit_refusal_is_saved(tmp_path):
    d = get(tmp_path)["hwkit"]["hwkit-refusal"]
    assert d["result"]["hardware_claim"] is None
    assert d["steps"]["step-preflight"]["hardware_claim_refused_because"] == "loopback target"


def test_vex_rows_match_the_triage_file(tmp_path):
    rows = get(tmp_path)["vex_rows"]
    expect = list(csv.DictReader((ROOT / "evidence/P09/vex/triage.csv").read_text().splitlines()))
    assert len(rows) == len(expect) == 71
    assert rows == expect
    assert {r["status"] for r in rows} <= {"affected", "fixed", "not_affected", "under_investigation"}
