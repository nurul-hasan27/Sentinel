"""lifecycle/pending-activation-check - unit test with a fake bench."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lc_pending", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, text, n): self.text, self.n = text, n
    async def ssh(self, cmd): return 0, f"{self.text}---\n{self.n}\n"


def run(bench, **params):
    p = {"expect_marker": "any", "expect_version": "", "expect_resumed": "any", "wait_s": 0, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events()); blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


NOTE = '{"device":"1_9","version":"1.1.0","since":5}\n'


def test_note_present_with_version_and_resumed():
    ctx, a = run(FakeBench(NOTE, 1), expect_marker="present", expect_version="1.1.0", expect_resumed="yes")
    assert all(x.ok for x in a) and ctx.outputs["marker_version"] == "1.1.0"


def test_absent_note_fails_a_present_expectation_and_passes_absent():
    ctx, a = run(FakeBench("", 0), expect_marker="present")
    assert not all(x.ok for x in a)
    ctx, a = run(FakeBench("", 0), expect_marker="absent", expect_resumed="no")
    assert all(x.ok for x in a)


def test_wrong_version_fails():
    ctx, a = run(FakeBench(NOTE, 0), expect_marker="present", expect_version="2.0.0")
    assert any(not x.ok for x in a)
