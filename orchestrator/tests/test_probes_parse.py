"""Parse functions of the SSH stream probes, fed with lines captured from the real BMC (fixtures)."""
import json
from pathlib import Path
from sentinel.probes import journal_probe, dbus_probe
from sentinel.normalizer import Normalizer

FIX = Path(__file__).parent / "fixtures"

class FakeConn: pass

def test_journal_parse_and_record_shape():
    p = journal_probe(FakeConn())
    raw = json.loads((FIX / "journal.jsonl").read_text().splitlines()[0])["raw"]
    rec = p.parse(json.dumps(raw), 1)
    assert rec["probe"] == "journal" and rec["ref"].startswith("journal:") and raw["MESSAGE"] in rec["text"]
    assert p.parse("not json", 2) is None

def test_dbus_parse_and_state_rule():
    p = dbus_probe(FakeConn())
    raw = json.loads((FIX / "dbus.jsonl").read_text().splitlines()[0])["raw"]
    rec = p.parse(json.dumps(raw), 1)
    assert rec["probe"] == "dbus" and rec["ref"].startswith("dbus:serial=")
    n = Normalizer()
    # systemd noise must NOT be mapped (regression: first rule flooded the trace)
    assert n.to_event(rec) is None
    state = {"probe": "dbus", "ref": "dbus:serial=1", "text": "signal PropertiesChanged /xyz/openbmc_project/state/bmc0 {}"}
    assert n.to_event(state)["title_plain"] == "A state value changed"

def test_metric_read_mapping():
    ev = Normalizer().to_event({"probe": "dbus", "ref": "dbus:get:1", "text": "GET Metric memory/free = 895037440.0"})
    assert ev["result"] == "memory/free = 895037440.0"
