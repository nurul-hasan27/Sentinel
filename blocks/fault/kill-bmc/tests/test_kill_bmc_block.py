"""fault/kill-bmc - unit test with a fake satellite: each mode calls the right action; the main BMC is refused."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace
import pytest

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("fault_kill_bmc", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class Sat:
    state = "running"; calls = []
    async def pause(self): self.calls.append("pause"); self.state = "paused"
    async def resume(self): self.calls.append("resume"); self.state = "running"
    def kill(self): self.calls.append("kill"); self.state = "killed"


def run(mode, n=1, sats=None):
    s = Sat(); s.calls = []
    b = SimpleNamespace(satellites={1: s} if sats is None else sats)
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, {"instance": n, "mode": mode})); return s, asyncio.run(blk.verify(ctx, {"instance": n, "mode": mode}))


@pytest.mark.parametrize("mode", ["pause", "resume", "kill"])
def test_each_mode_calls_its_action_and_ends_in_its_state(mode):
    s, a = run(mode); assert s.calls == [mode] and all(x.ok for x in a)


def test_the_main_bmc_and_a_missing_satellite_are_refused():
    with pytest.raises(RuntimeError): run("pause", n=0)
    with pytest.raises(RuntimeError): run("pause", n=3)
