"""signal/cper-stored — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("cper_stored", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Bench:
    def __init__(self, listing, sent): self.listing, self.sent_hashes, self.raw = listing, sent, []
    async def ssh(self, cmd): return 0, self.listing
    def sink(self, rec): self.raw.append(rec)


def test_all_reports_present():
    b = Bench("aa  f1\nbb  f2\n", {1: "aa", 2: "bb"})
    ctx, em, a = run(b, {"within_s": 1, "allow_duplicates": True})
    assert ctx.outputs["missing"] == 0 and ctx.outputs["stored_files"] == 2 and all(x.ok for x in a)


def test_missing_report_fails():
    ctx, em, a = run(Bench("aa  f1\n", {1: "aa", 2: "bb"}), {"within_s": 1, "allow_duplicates": True})
    assert ctx.outputs["missing"] == 1 and not all(x.ok for x in a)


def test_duplicates_counted_and_optionally_refused():
    ctx, em, a = run(Bench("aa  f1\naa  f2\n", {1: "aa"}), {"within_s": 1, "allow_duplicates": False})
    assert ctx.outputs["duplicates"] == 1 and not all(x.ok for x in a)
    ctx, em, a = run(Bench("aa  f1\naa  f2\n", {1: "aa"}), {"within_s": 1, "allow_duplicates": True})
    assert all(x.ok for x in a)
