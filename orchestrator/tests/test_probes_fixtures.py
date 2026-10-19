"""Probe records captured from a REAL run (2026-10-20, runs/…-hello-bmc), replayed through the normalizer.
Fixtures are recordings of real probe output, not invented data; sample=false."""
import json
from pathlib import Path
from sentinel.normalizer import Normalizer
from sentinel.trace import validate_event

FIX = Path(__file__).parent / "fixtures"

def recs(name): return [json.loads(l) for l in (FIX / name).read_text().splitlines()]

def test_fixtures_have_probe_and_ref():
    for f in ("serial.jsonl", "journal.jsonl", "dbus.jsonl", "redfish.jsonl", "qmp.jsonl"):
        for r in recs(f):
            assert r["probe"] and r["ref"] and "text" in r

def test_serial_boot_milestones_map_to_valid_events():
    n = Normalizer(); titles = []
    for i, r in enumerate(recs("serial.jsonl")):
        ev = n.to_event(r)
        if ev:
            full = {"schema": "sentinel.trace/v1", "scenario_id": "t", "run_id": "r", "seq": i, "t_ms": i,
                    "ts": "2026-10-20T00:00:00Z", **ev}
            assert validate_event(full) == [], validate_event(full)
            titles.append(ev["title_plain"])
    assert "Boot loader starts" in titles and "Linux kernel starts" in titles

def test_redfish_record_maps():
    ev = Normalizer().to_event(recs("redfish.jsonl")[0])
    assert ev["source"]["probe"] == "redfish" and "HTTP 200" in ev["result"]

def test_unmapped_noise_is_skipped_not_invented():
    n = Normalizer()
    assert n.to_event({"probe": "journal", "ref": "j:1", "text": "dropbear[1]: Child connection"}) is None
