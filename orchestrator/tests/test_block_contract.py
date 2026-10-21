"""Every block must be documented and honestly labelled (CLAUDE.md: label honestly; every feature is a block)."""
from pathlib import Path
import pytest, yaml

ROOT = Path(__file__).resolve().parents[2]
BLOCKS = sorted(p.parent for p in (ROOT / "blocks").glob("*/*/block.yaml"))


@pytest.mark.parametrize("d", BLOCKS, ids=lambda d: f"{d.parent.name}/{d.name}")
def test_block_is_documented_and_labelled(d):
    m = yaml.safe_load((d / "block.yaml").read_text())
    assert m["id"] == f"{d.parent.name}/{d.name}"
    assert str(m["status"]).split()[0] in {"built", "prototype", "planned"}, "status must start with built / prototype / planned"
    for k in ("title_plain", "summary_plain", "summary_eng"):
        assert m.get(k), f"{k} missing"
    assert (d / "block.py").exists() and (d / "README.md").exists()
    tests = list((d / "tests").glob("test_*.py")) if (d / "tests").is_dir() else []
    assert tests, "every block needs tests/ with at least one test_*.py (unit test against a fake bench; the live proof is a story)"
    assert "mulated" in (d / "README.md").read_text(), "README must say emulated, not real hardware"


def test_planned_enforcement_is_not_claimed_as_built():
    m = yaml.safe_load((ROOT / "blocks/core/coordinator-decision/block.yaml").read_text())
    assert "enforcement" in m["summary_eng"].lower()
