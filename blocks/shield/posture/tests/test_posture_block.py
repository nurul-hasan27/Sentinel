"""shield/posture - unit test with the fact gathering faked (the live proof is story E17)."""
import asyncio, importlib.util, tempfile
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("posture_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

GOOD = {"ipmi_port_open": False, "ipmi_enabled": False, "password_change_required": True, "signing_key_installed": True, "signing_key_public": False,
        "undocumented_ports": [], "anonymous_codes": {"/a": 401}, "baked_keys": False, "lockout_threshold": 3, "min_password_length": 8, "http_port_open": False}


class Events(list):
    def __call__(self, **k): self.append(k)


def run(monkeypatch, facts, params):
    async def gather(b, image): return facts
    monkeypatch.setattr(blockmod, "gather", gather)
    sunk = []
    ctx = SimpleNamespace(bench=SimpleNamespace(sink=sunk.append), emit=Events(), run_dir=Path(tempfile.mkdtemp()), outputs={})
    p = {"image": "default", "min_score": 0, "max_score": 100, "expect_failed": "", "settle_s": 0, **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, sunk, asyncio.run(blk.verify(ctx, p))


def test_good_facts_score_100_with_one_event_per_item_and_a_report_file(monkeypatch):
    ctx, sunk, a = run(monkeypatch, GOOD, {"min_score": 100})
    assert ctx.outputs["score"] == 100 and all(x.ok for x in a) and len(sunk) == 10 and (ctx.run_dir / "posture.txt").read_text().startswith("score 100/100")


def test_default_like_facts_fail_the_expected_items(monkeypatch):
    f = {**GOOD, "ipmi_port_open": True, "ipmi_enabled": True, "password_change_required": False, "signing_key_installed": False, "signing_key_public": False, "undocumented_ports": ["5900/tcp"]}
    ctx, sunk, a = run(monkeypatch, f, {"max_score": 50, "expect_failed": "ipmi-lan-off,default-password-forced,signature-check-on,signing-key-not-public,no-undocumented-ports"})
    assert all(x.ok for x in a), [x for x in a if not x.ok]


def test_wrong_expectation_is_a_failure(monkeypatch):
    ctx, sunk, a = run(monkeypatch, GOOD, {"max_score": 50})
    assert not all(x.ok for x in a)
