"""lifecycle/standby-first-update - parsing and verdicts (the live proof is story E39b)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lc_sfu", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


def test_version_of_os_release():
    assert blockmod.version_of('NAME="OpenBMC"\nVERSION_ID="2.18-a1b2c3"\n') == "2.18-a1b2c3"
    assert blockmod.version_of("") == ""
    assert blockmod.version_of('VERSION_ID=none\n0123456789abcdef0123456789abcdef  /usr/bin/sentinel-coordinator\n') == "none-01234567"


def verdict(o, **params):
    p = {"instance": 2, "partner": 1, "image": "x", "expect_version_change": True, "timeout_s": 60, **params}
    return asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=o), p))


def test_passes_when_passive_caught_up_and_version_changed():
    o = {"role": "passive", "copy_size": 9, "ledger_size": 9, "version_before": "a", "version_after": "b"}
    assert all(x.ok for x in verdict(o))
    assert not all(x.ok for x in verdict({**o, "version_after": "a"}))
    assert all(x.ok for x in verdict({**o, "version_after": "a"}, expect_version_change=False))
    assert not all(x.ok for x in verdict({**o, "copy_size": 3}))
    assert not all(x.ok for x in verdict({**o, "role": "active"}))
