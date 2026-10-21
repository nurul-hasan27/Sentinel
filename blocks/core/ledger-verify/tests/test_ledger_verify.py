"""core/ledger-verify — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("ledger_verify_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


import json, tempfile

EV = Path(__file__).resolve().parents[4] / "evidence/P04/final/e06-genuine-device"      # a real ledger recorded from the emulated BMC


class Bench:
    def __init__(self, lines, pub): self.lines, self.pub, self.events, self.calls = lines, pub, [], []
    async def coord_call(self, method, sig="", *args):
        self.calls.append(method); return [self.pub]
    async def ledger_lines(self): return self.lines
    def ssh_event(self, *a, **k): self.events.append((a, k))


def go(lines, expect, **extra):
    d = Path(tempfile.mkdtemp())
    pub = (EV / "ledger.pub").read_text().strip()
    ctx = SimpleNamespace(bench=Bench(lines, pub), run_dir=d)
    p = {"expect": expect, "expect_index": -1, "checkpoint": False}; p.update(extra)
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p)), d


def test_a_real_untouched_ledger_verifies_and_pins_a_witness():
    lines = (EV / "ledger.jsonl").read_text().splitlines()
    ctx, a, d = go(lines, "ok")
    assert ctx.outputs["ok"] and all(x.ok for x in a) and (d / "ledger.witness.json").exists() and (d / "ledger.jsonl").exists()


def test_an_edited_entry_is_named():
    lines = (EV / "ledger.jsonl").read_text().splitlines()
    e = json.loads(lines[1]); e["ts"] = "2025-01-01T00:00:00Z"; lines[1] = json.dumps(e, separators=(",", ":"))
    ctx, a, d = go(lines, "broken", expect_index=1)
    assert not ctx.outputs["ok"] and ctx.outputs["first_bad_index"] == 1 and all(x.ok for x in a)


def test_tampering_that_goes_unnoticed_fails_the_story():
    lines = (EV / "ledger.jsonl").read_text().splitlines()
    ctx, a, d = go(lines, "broken")
    assert not all(x.ok for x in a)


def test_checkpoint_requested_unless_already_tampered():
    lines = (EV / "ledger.jsonl").read_text().splitlines()
    ctx, a, d = go(lines, "ok", checkpoint=True)
    assert "Checkpoint" in ctx.bench.calls
