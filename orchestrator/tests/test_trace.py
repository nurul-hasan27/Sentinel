import json
from sentinel.trace import validate_event, validate_run

def test_valid_event(good_event):
    assert validate_event(good_event) == []

def test_missing_source(good_event):
    del good_event["source"]
    assert any("missing required field 'source'" in p for p in validate_event(good_event))

def test_bad_kind(good_event):
    good_event["kind"] = "banana"
    assert any("kind" in p for p in validate_event(good_event))

def test_unknown_probe(good_event):
    good_event["source"]["probe"] = "magic"
    assert any("source.probe" in p for p in validate_event(good_event))

def test_bad_bytes_hex(good_event):
    good_event["bytes_hex"] = "xyz"
    assert any("bytes_hex" in p for p in validate_event(good_event))

def test_extra_field_rejected(good_event):
    good_event["surprise"] = 1
    assert validate_event(good_event)

def test_run_time_backwards_and_sample(tmp_path, good_event):
    e2 = dict(good_event, seq=1, t_ms=0, sample=True); e1 = dict(good_event, t_ms=50)
    p = tmp_path / "t.jsonl"; p.write_text("\n".join(json.dumps(e) for e in (e1, e2)))
    probs = validate_run(p)
    assert any("backwards" in x for x in probs) and any("sample" in x for x in probs)
    assert not any("sample" in x for x in validate_run(p, live=False))
