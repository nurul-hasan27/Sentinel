"""test_gate_tools.py — the phase-approval script and the guard hook, run in a scratch repository (never in this repository).
Plain English: proves that plan approval and research-stage approval (R1, R2 ...) work in order, and that the hook still blocks every way for Claude to create or
change an approval marker, including the new APPROVED-R<n> names. Docs: docs/adr/0033-split-p07-into-p07a-and-p07h.md."""
import json, shutil, subprocess
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
APPROVE = ROOT / "scripts" / "approve.sh"
GUARD = ROOT / ".claude" / "hooks" / "guard.sh"
pytestmark = pytest.mark.skipif(shutil.which("jq") is None or shutil.which("git") is None, reason="needs jq and git")


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "scripts").mkdir()
    shutil.copy(APPROVE, tmp_path / "scripts" / "approve.sh")
    for d in ("P99-base", "P99h-research", "P99a-build"):
        (tmp_path / "docs" / "phases" / d).mkdir(parents=True)
        (tmp_path / "docs" / "phases" / d / "PLAN.md").write_text(f"plan {d}\n")
    return tmp_path


def run(repo, *args):
    return subprocess.run(["bash", "scripts/approve.sh", *args], cwd=repo, capture_output=True, text=True)


def marker(repo, d, name="APPROVED"):
    return repo / "docs" / "phases" / d / name


def test_plan_approval_records_who_when_and_the_plan_hash_and_is_idempotent(repo):
    r = run(repo, "P99h", "looks right")
    assert r.returncode == 0 and "Approved P99h plan" in r.stdout
    text = marker(repo, "P99h-research").read_text()
    assert "Approved by:" in text and "PLAN.md sha256:" in text and "Note: looks right" in text and "Stage:" not in text
    again = run(repo, "P99h")
    assert again.returncode == 0 and "already approved" in again.stdout


def test_other_phase_names_do_not_collide(repo):
    assert run(repo, "P99").returncode == 0
    assert marker(repo, "P99-base").exists() and not marker(repo, "P99h-research").exists() and not marker(repo, "P99a-build").exists()


def test_a_stage_needs_the_plan_and_the_previous_stage(repo):
    r = run(repo, "P99h", "R1")
    assert r.returncode == 1 and "approve the plan first" in r.stdout and not marker(repo, "P99h-research", "APPROVED-R1").exists()
    assert run(repo, "P99h").returncode == 0
    r = run(repo, "P99h", "R2")
    assert r.returncode == 1 and "needs APPROVED-R1" in r.stdout
    assert run(repo, "P99h", "R1", "sources read").returncode == 0
    t = marker(repo, "P99h-research", "APPROVED-R1").read_text()
    assert "Stage: R1" in t and "Note: sources read" in t and "PLAN.md sha256:" in t
    assert run(repo, "P99h", "R2").returncode == 0
    again = run(repo, "P99h", "R2")
    assert again.returncode == 0 and "already approved" in again.stdout


def test_unknown_phase_and_missing_arguments_fail(repo):
    assert run(repo, "P42").returncode == 1
    assert run(repo).returncode != 0


def guard(tool, **inp):
    r = subprocess.run(["bash", str(GUARD)], input=json.dumps({"tool_name": tool, "tool_input": inp}), capture_output=True, text=True)
    return r.returncode, r.stderr


@pytest.mark.parametrize("name", ["APPROVED", "APPROVED-R1", "APPROVED-R12", "docs/phases/P07h-x/APPROVED-R3"])
def test_the_hook_blocks_writing_any_approval_marker(name):
    for tool in ("Write", "Edit", "MultiEdit"):
        code, err = guard(tool, file_path=f"/work/docs/phases/P07h-x/{name}" if "/" not in name else "/work/" + name)
        assert code == 2 and "only Nurul approves" in err, (tool, name)


def test_the_hook_allows_ordinary_files_and_still_protects_upstream_clones():
    assert guard("Write", file_path="/work/docs/phases/P07h-x/PLAN.md")[0] == 0
    assert guard("Write", file_path="/work/docs/phases/P07h-x/NOT-APPROVED-notes.md")[0] == 0
    assert guard("Write", file_path="/work/upstream/pldm/x.cpp")[0] == 2


def test_the_hook_blocks_shell_ways_round_it_but_allows_reading():
    assert guard("Bash", command="bash scripts/approve.sh P07h R1")[0] == 2
    assert guard("Bash", command="echo ok > docs/phases/P07h-x/APPROVED-R1")[0] == 2
    assert guard("Bash", command="touch docs/phases/P07h-x/APPROVED-R2")[0] == 2
    assert guard("Bash", command="rm docs/phases/P07h-x/APPROVED")[0] == 2
    assert guard("Bash", command="cat docs/phases/P07h-x/APPROVED-R1")[0] == 0
    assert guard("Bash", command="ls docs/phases")[0] == 0
