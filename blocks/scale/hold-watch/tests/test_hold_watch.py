"""scale/hold-watch — summary arithmetic and verdicts (the live proof is story E39b)."""
import asyncio, importlib.util, sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "orchestrator"))
_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("hold_watch", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

P = {"mode": "check", "expect_holds": ["leak-critical"], "interval_s": 1, "max_s": 60, "max_no_active_s": 25}


def test_entry_hashes_skip_unreadable_lines():
    assert blockmod.entry_hashes('{"hash":"a"}\nnot json\n{"hash":"b"}\n') == ["a", "b"]


def test_summary_counts_gaps_and_the_no_active_window():
    s = [{"t": 0, "active": 1, "holds": ["leak-critical"]}, {"t": 1, "active": None, "holds": None}, {"t": 5, "active": None, "holds": None},
         {"t": 18, "active": 2, "holds": ["leak-critical"]}, {"t": 19, "active": 2, "holds": []}]
    o = blockmod.summarise(s, ["leak-critical"])
    assert o["gap_polls"] == 1 and o["first_gap_t"] == 19 and o["longest_no_active_s"] == 5 and o["instances_seen_active"] == [1, 2]


def verdict(o):
    return asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=o), P))


GOOD = {"mode": "check", "polls": 60, "polls_with_active": 50, "gap_polls": 0, "first_gap_t": None, "instances_seen_active": [1, 2], "longest_no_active_s": 18.0,
        "both_active_polls": 0, "takeover_seen": True, "old_entries": 9, "missing_entries": 0, "copy_read": True}


def test_clean_takeover_passes():
    assert all(a.ok for a in verdict(GOOD))


def test_a_gap_a_lost_entry_or_no_takeover_fails():
    assert not all(a.ok for a in verdict({**GOOD, "gap_polls": 1}))
    assert not all(a.ok for a in verdict({**GOOD, "missing_entries": 1}))
    assert not all(a.ok for a in verdict({**GOOD, "takeover_seen": False, "instances_seen_active": [1]}))
    assert not all(a.ok for a in verdict({**GOOD, "longest_no_active_s": 40.0}))
    assert not all(a.ok for a in verdict({**GOOD, "both_active_polls": 2}))
