"""scale/rack-holds - the entry counting and the verdicts (the live proof is story E24b)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("scale_rack_holds", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def test_has_message_counts_matching_entries_only():
    js = {"Members": [{"MessageId": "Environmental.1.1.LeakDetectedCritical"}, {"MessageId": "OpenBMC.0.5.InventoryAdded"}, {"MessageId": "Environmental.1.1.LeakDetectedCritical"}]}
    assert blockmod.has_message(js, "LeakDetectedCritical") == 2
    assert blockmod.has_message({}, "x") == 0 and blockmod.has_message(None, "x") == 0


def test_verdicts():
    ok = {"via_found": 1, "direct_found": 1, "via_s": 4.0, "holds_on_satellite": ["leak-critical"]}
    p = {"n": 1, "name": "rack-a", "message_id": "LeakDetectedCritical", "wait_s": 10}
    assert all(x.ok for x in asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=ok), p)))
    assert not all(x.ok for x in asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs={**ok, "via_found": 0}), p)))
