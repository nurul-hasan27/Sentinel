"""fault/restart-coordinator — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("restart_coordinator", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

import json


class Bench:
    def __init__(self, mode="600", holds=("drain-recommended",)):
        self.mode, self.holds, self.events, self.lines = mode, list(holds), [], ['{"type":"x"}']
    async def ledger_lines(self): return self.lines
    async def ssh(self, cmd):
        if cmd.startswith("systemctl restart"):
            self.lines = self.lines + [json.dumps({"type": "daemon_started", "body": {"entries_on_start": 4}})]
            return 0, ""
        return 0, self.mode + "\n"
    async def coord_call(self, method, sig="", *args): return [self.holds]
    def ssh_event(self, *a, **k): self.events.append((a, k))


def test_holds_and_private_key_after_restart():
    ctx, em, a = run(Bench(), {"wait_s": 2})
    assert ctx.outputs["holds_after"] == ["drain-recommended"] and ctx.outputs["restarted_entries"] == 4 and all(x.ok for x in a)


def test_a_world_readable_key_fails():
    ctx, em, a = run(Bench(mode="644"), {"wait_s": 2})
    assert not all(x.ok for x in a)
