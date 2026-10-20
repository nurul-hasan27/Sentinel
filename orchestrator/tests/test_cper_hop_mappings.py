"""The CPER hop mappings, tested on real probe lines taken from the P03 E05 run (not invented)."""
import json
from pathlib import Path
from sentinel.normalizer import Normalizer

FIX = Path(__file__).parent / "fixtures" / "p03-hops.jsonl"


def test_every_recorded_hop_line_becomes_an_event_with_its_probe():
    n = Normalizer()
    recs = [json.loads(l) for l in FIX.read_text().splitlines()]
    assert len(recs) == 6
    evs = [n.to_event(r) for r in recs]
    assert all(evs), [r["text"][:60] for r, e in zip(recs, evs) if not e]
    assert [e["source"]["probe"] for e in evs] == ["journal", "dbus", "dbus", "dbus", "dbus", "dbus"]
    titles = [e["title_plain"] for e in evs]
    assert "The CPER processor received the report" in titles and "Someone asked the Safety Coordinator for a decision" in titles
    assert evs[0]["result"].startswith("472 bytes")


def test_recorded_flagship_trace_shows_the_processor_and_log_hops():
    """Evidence run: the hops between 'report received' and 'Coordinator concluded' are in the trace with real probes."""
    import pytest
    p = Path(__file__).resolve().parents[2] / "evidence/P03/final/hbm-error-to-verdict/trace.jsonl"
    if not p.exists(): pytest.skip("evidence not recorded")
    ev = [json.loads(l) for l in p.read_text().splitlines()]
    want = {"The CPER processor received the report": "journal", "A log entry is created for the report": "dbus",
            "The log entry now exists": "dbus", "The original report bytes are fetched": "dbus",
            "Someone asked the Safety Coordinator for a decision": "dbus"}
    for title, probe in want.items():
        assert any(e["title_plain"] == title and e["source"]["probe"] == probe for e in ev), title
