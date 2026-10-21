"""fault/ledger-tamper — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("ledger_tamper", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=ctx_extra.get("run_dir", Path("/tmp")), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


class Bench:
    def __init__(self, lines): self.lines, self.events, self.cmds = list(lines), [], []
    async def ledger_lines(self): return list(self.lines)
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        if "head -n" in cmd:
            k = int(cmd.split("head -n ")[1].split(" ")[0]); self.lines = self.lines[:k]
        elif "s/" in cmd:
            n = int(cmd.split("sed -i '")[1].split("s/")[0]); self.lines[n - 1] = self.lines[n - 1].replace('"ts":"2026-', '"ts":"2025-')
        elif "d'" in cmd:
            n = int(cmd.split("sed -i '")[1].split("d'")[0]); del self.lines[n - 1]
        return 0, ""
    def ssh_event(self, *a, **k): self.events.append((a, k))


LINES = ['{"i":0,"ts":"2026-10-21"}', '{"i":1,"ts":"2026-10-21"}', '{"i":2,"ts":"2026-10-21"}']


def test_edit_changes_one_line_and_flags_the_bench():
    b = Bench(LINES)
    ctx, em, a = run(b, {"mode": "edit_entry", "index": 1})
    assert b.lines[1].count("2025") == 1 and b.lines[0] == LINES[0] and b.ledger_tampered and all(x.ok for x in a)


def test_delete_and_truncate_change_the_count():
    ctx, em, a = run(Bench(LINES), {"mode": "delete_entry", "index": 0})
    assert ctx.outputs["entries_after"] == 2
    ctx, em, a = run(Bench(LINES), {"mode": "truncate", "index": 1})
    assert ctx.outputs["entries_after"] == 1


def test_index_out_of_range_and_no_op_are_errors_not_silent_passes():
    import pytest
    with pytest.raises(RuntimeError): run(Bench(LINES), {"mode": "edit_entry", "index": 9})
    with pytest.raises(RuntimeError): run(Bench(['{"i":0,"ts":"2024-01-01"}']), {"mode": "edit_entry", "index": 0})
