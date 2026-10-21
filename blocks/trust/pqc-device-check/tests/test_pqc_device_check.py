"""trust/pqc-device-check — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("pqc_check", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "emulators"))
from spdm import identities as I


class Bench:
    def __init__(self): self.records = []
    def sink(self, rec): self.records.append(rec)


def fake_probe(challenge_ok, algo_line=True):
    def probe(identity, timeout=60.0):
        return I.Result(identity, chain_ok=True, challenge_ok=challenge_ok, log=("pqc_asym - 0x00000002\n" if algo_line else ""))
    return probe


def test_ml_dsa_negotiated_and_challenge_verified(monkeypatch):
    monkeypatch.setattr(I, "probe", fake_probe(True))
    ctx, em, a = run(Bench(), {"identity": "pqc"})
    assert ctx.outputs["algorithm"] == "ML-DSA-65" and ctx.outputs["through_bmc"] is False and all(x.ok for x in a)
    assert "PROTOTYPE" in ctx.bench.records[0]["event"]["title_plain"]


def test_failed_challenge_or_missing_algorithm_fails(monkeypatch):
    monkeypatch.setattr(I, "probe", fake_probe(False))
    assert not all(x.ok for x in run(Bench(), {"identity": "pqc"})[2])
    monkeypatch.setattr(I, "probe", fake_probe(True, algo_line=False))
    assert not all(x.ok for x in run(Bench(), {"identity": "pqc"})[2])
