from sentinel.normalizer import Normalizer

def test_maps_known_line_and_skips_unknown():
    n = Normalizer()
    ev = n.to_event({"probe": "emulator", "ref": "serial.log:10", "text": "[  OK  ] Started Phosphor BMC State Manager."})
    assert ev["title_plain"] == "State manager is running" and ev["source"] == {"probe": "emulator", "ref": "serial.log:10"}
    assert n.to_event({"probe": "emulator", "ref": "serial.log:11", "text": "random noise"}) is None

def test_probe_must_match():
    n = Normalizer()
    assert n.to_event({"probe": "journal", "ref": "x", "text": "login:"}) is None
