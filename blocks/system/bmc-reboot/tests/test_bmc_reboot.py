"""system/bmc-reboot — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("bmc_reboot", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Bench:
    async def reboot(self, mode, timeout): self.mode = (mode, timeout)


def test_reboot_passes_mode_and_timeout():
    b = Bench()
    ctx, em, a = run(b, {"mode": "hard", "timeout_s": 90})
    assert b.mode == ("hard", 90) and "hard" in em[0]["title_plain"]
    assert ctx.outputs["reboot_seconds"] >= 0
