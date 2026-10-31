"""Ledger endpoint, tested against the real recorded E05 (intact) and E27 (tampered) evidence runs — no invented data."""
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sentinel.server import create_app

EV = Path(__file__).resolve().parents[2] / "evidence/P03/final"
pytestmark = pytest.mark.skipif(not (EV / "e27-ledger-tamper/ledger.jsonl").exists(), reason="P03 evidence not recorded yet")


def _client(tmp_path):
    for n in ("e05-fatal-drain", "e27-ledger-tamper", "e27c-ledger-truncate"):
        (tmp_path / n).symlink_to(EV / n)
    return TestClient(create_app(runs_dir=tmp_path, stories_dir=tmp_path))


def test_intact_ledger_verifies(tmp_path):
    r = _client(tmp_path).get("/api/runs/e05-fatal-drain/ledger").json()
    assert r["ok"] and r["entries"][0]["index"] == 0


def test_tampered_ledger_names_entry(tmp_path):
    r = _client(tmp_path).get("/api/runs/e27-ledger-tamper/ledger").json()
    assert not r["ok"] and r["first_bad_index"] == 1


def test_no_ledger_is_404(tmp_path):
    assert _client(tmp_path).get("/api/runs/nope/ledger").status_code == 404


def test_truncation_is_not_shown_as_verified(tmp_path):
    r = _client(tmp_path).get("/api/runs/e27c-ledger-truncate/ledger").json()
    assert not r["ok"] and "truncat" in r["reason"]


def test_chain_view_has_previous_hashes(tmp_path):
    e = _client(tmp_path).get("/api/runs/e05-fatal-drain/ledger").json()["entries"]
    assert e[1]["prev"] == e[0]["hash"]


def test_verify_button_endpoint_rechecks_and_reports_time_and_file_hash(tmp_path):
    c = _client(tmp_path)
    r = c.post("/api/runs/e27-ledger-tamper/ledger/verify").json()
    assert not r["ok"] and r["first_bad_index"] == 1 and r["checked_at"].endswith("Z") and len(r["file_sha256"]) == 64
    assert c.post("/api/runs/e05-fatal-drain/ledger/verify").json()["ok"]


def test_broken_public_key_is_a_clear_422_not_a_500(tmp_path):
    """The P07a E37/E38 bundles saved ledger.pub as 'a'; the API must say so plainly."""
    run = Path(__file__).resolve().parents[2] / "evidence/P07a/final/e38-bmc-restart-prepared-run1"
    if not (run / "ledger.pub").exists():
        pytest.skip("P07a evidence not present")
    (tmp_path / "e38").symlink_to(run)
    r = TestClient(create_app(runs_dir=tmp_path, stories_dir=tmp_path)).get("/api/runs/e38/ledger")
    assert r.status_code == 422 and "not a valid Ed25519 public key" in r.text
