"""Tests for the P10 run record exporter, checker and catalog (bench/export-record.py, check-records.py, build-catalog.py).
Plain English: the organised record of a run must be valid, repeatable, and derived only from the raw files."""
import json, shutil, subprocess, sys
from pathlib import Path
import jsonschema, pytest

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "evidence/P07h-A1/final/e20b-update-one-pass-r1"
STORY = ROOT / "stories/e20b-update-one-pass.yaml"
pytestmark = pytest.mark.skipif(not BUNDLE.exists(), reason="saved bundle missing")


def run(*a):
    return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, cwd=ROOT)


@pytest.fixture()
def bundle(tmp_path):
    d = tmp_path / "attempt-1"
    shutil.copytree(BUNDLE, d)
    p = run(ROOT / "bench/export-record.py", d, "--story-file", STORY, "--image-name", "evb-test")
    assert p.returncode == 0, p.stderr
    return d


def test_record_is_valid_and_complete(bundle):
    r = json.loads((bundle / "record.json").read_text())
    jsonschema.validate(r, json.loads((ROOT / "orchestrator/schemas/run-record.v1.schema.json").read_text()))
    assert r["run"]["story"] == "e20b-update-one-pass" and r["run"]["ok"] is True and r["run"]["emulated"] is True
    assert [s["n"] for s in r["steps"]] == list(range(1, 11))
    blocks = [s for s in r["steps"] if s["kind"] == "block"]
    assert all(s["title_plain"] and s["summary_eng"] for s in blocks)          # both views exist for every block step
    assert any(s["kind"] == "pause" and s["pause_text"] for s in r["steps"])
    assert len(r["events"]) == 65 and r["flow"]["edges"] and r["flow"]["nodes"]
    assert (bundle / "logs/summary.plain.md").exists() and (bundle / "logs/summary.engineering.md").exists()
    assert list((bundle / "logs/journal-by-unit").glob("*.log"))


def test_recompute_is_identical_and_detects_change(bundle):
    assert run(ROOT / "bench/export-record.py", bundle, "--story-file", STORY, "--image-name", "evb-test", "--check").returncode == 0
    rec = bundle / "record.json"
    rec.write_text(rec.read_text().replace('"ok": true', '"ok": false', 1))
    assert run(ROOT / "bench/export-record.py", bundle, "--story-file", STORY, "--image-name", "evb-test", "--check").returncode == 1


def test_checker_passes_good_and_fails_missing_logs(bundle):
    assert run(ROOT / "bench/check-records.py", bundle.parent).returncode == 0
    shutil.rmtree(bundle / "logs")
    p = run(ROOT / "bench/check-records.py", bundle.parent)
    assert p.returncode == 1 and "MISSING" in p.stdout


def test_catalog_lists_every_story_and_never_calls_carried_stories_p10_runs():
    p = run(ROOT / "bench/build-catalog.py")
    assert p.returncode == 0, p.stderr
    st = json.loads((ROOT / "evidence/P10/index/stories.json").read_text())
    assert len(st) == len(list((ROOT / "stories").glob("*.yaml")))
    for s in st:
        assert s["evidence_status"] in ("rerun-p10", "carried")
        if s["evidence_status"] == "carried":
            assert s["p10_runs"] == [] and s["reason"]
