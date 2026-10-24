"""lifecycle/bmc-recover — unit test with a fake bench: the damaged image is made, the fallback happens only on timeout, and the temporary image is removed."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_bmc_recover", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, fail_first=True):
        self.fail_first, self.starts, self.stops, self.seen_image_sizes = fail_first, [], 0, []
        self.image_name = "current"
    async def start_qemu(self, xip, lanes=False):
        self.starts.append(self.image_name)
        f = blockmod.B.ROOT / "bench/.cache" / f"{self.image_name}.static.mtd"
        if f.exists(): self.seen_image_sizes.append((f.read_bytes()[:16] == b"\0" * 16, f.stat().st_size))
    async def wait_redfish(self, t):
        if self.fail_first and len(self.starts) == 1: raise TimeoutError("no redfish")
        return 1
    async def open_ssh_probes(self): pass
    async def stop_qemu(self): self.stops += 1


def run(bench, **params):
    p = {"corrupt": "zero-boot", "good_image": "current", "timeout_s": 60, "limit_s": 9999, "lanes": "off", "prepare": False, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events(), run_dir=Path("/tmp/20261022T000000-x-123456"), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_a_damaged_image_a_leads_to_the_fallback_and_the_temporary_image_is_removed(monkeypatch):
    b = FakeBench(); ctx, a = run(b)
    assert ctx.outputs["used_fallback"] and b.stops == 1 and b.starts[0].startswith("p07a-damaged-") and b.starts[1] == "current"
    assert b.seen_image_sizes[0][0], "the first bytes of image A were zeroed"
    assert not list((blockmod.B.ROOT / "bench/.cache").glob("p07a-damaged-*"))


def test_a_good_image_answers_and_is_not_abandoned():
    b = FakeBench(fail_first=False); ctx, a = run(b, corrupt="none")
    assert not ctx.outputs["used_fallback"] and b.stops == 0 and all(x.ok for x in a if "abandoned" in x.name or "exactly" in x.name)


def test_prepare_asks_the_coordinator_arms_the_rack_and_stops_the_old_bmc_before_the_damaged_image_starts():
    class Thermal:
        def state(self): return {"plant": {"max_temp_c": 55.5}, "host": {"tripped": False, "work_done_s": 400.0, "alarms": [{"after_s": 30.6}]}}
    b = FakeBench(); b.thermal = Thermal(); b.conn = object()
    calls = []
    async def coord_call(m, sig="", *a): calls.append((m, a)); return [["allow", "default-allow", "ok", 3, True, "", 9]]
    b.coord_call = coord_call
    ctx, a = run(b, prepare=True)
    assert calls == [("PrepareBlindWindow", ("bmc-update",))] and b.stops == 2, "old BMC stopped, then the fallback stop"
    assert ctx.outputs["rack_armed"] and ctx.outputs["max_temp_c"] == 55.5 and all(x.ok for x in a if "rack" in x.name or "Coordinator" in x.name or "work" in x.name)
