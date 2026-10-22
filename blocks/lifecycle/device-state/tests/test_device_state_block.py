"""lifecycle/device-state — unit test with a fake bench."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_device_state", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)


class Banks:
    active, pending = "A", "B"; version = "1.0.0"
    def info(self, n): return {"version": {"A": "1.0.0", "B": "1.1.0"}[n]}
    def _get(self, n): return b"x"
    def pending_info(self): return {"version": "1.1.0"}


def run(params, out="ALIVE\nVERSION=1.0.0\n"):
    async def ssh(cmd): return 0, out
    bench = SimpleNamespace(devices={"a": SimpleNamespace(banks=Banks())}, accel=None, ssh=ssh)
    ctx = SimpleNamespace(bench=bench, emit=lambda **k: None, outputs={})
    p = {"expect_version": "", "expect_pending": "", "expect_bmc_version": "", "expect_alive": True, "expect_record": "", "record_wait_s": 1, "alive_wait_s": 0, **params}
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx.outputs, asyncio.run(blk.verify(ctx, p))


def test_reads_both_views_and_checks_expectations():
    o, a = run({"expect_version": "1.0.0", "expect_pending": "1.1.0", "expect_bmc_version": "1.0.0"})
    assert o["banks"] == {"A": "1.0.0", "B": "1.1.0"} and o["bmc_alive"] and all(x.ok for x in a)


def test_a_silent_device_fails_the_alive_check():
    o, a = run({}, out="VERSION=\n")
    assert not o["bmc_alive"] and not all(x.ok for x in a)


def test_it_waits_for_the_bmc_to_see_the_device_again_after_a_bmc_reboot():
    answers = iter([(0, "VERSION=\n"), (0, "ALIVE\nVERSION=1.0.0\n")])
    async def ssh(cmd): return next(answers)
    bench = SimpleNamespace(devices={"a": SimpleNamespace(banks=Banks())}, accel=None, ssh=ssh)
    ctx = SimpleNamespace(bench=bench, emit=lambda **k: None, outputs={})
    p = {"expect_version": "", "expect_pending": "", "expect_bmc_version": "1.0.0", "expect_alive": True, "expect_record": "", "record_wait_s": 1, "alive_wait_s": 30}
    import time; real = asyncio.sleep
    async def quick(_): await real(0)
    m.asyncio.sleep = quick
    try:
        ctx.outputs = asyncio.run(m.Impl().run(ctx, p))
    finally:
        m.asyncio.sleep = real
    assert ctx.outputs["bmc_alive"] and ctx.outputs["bmc_version"] == "1.0.0"
