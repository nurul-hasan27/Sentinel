"""lifecycle/reset-path — unit test with a fake device: what is asserted for each expectation."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_reset_path", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeAcc:
    def __init__(self, switches=False, events=("reboot", "permit-missing", "ready")):
        self.banks = SimpleNamespace(version="1.0.0", pending="B"); self.fw_events = []; self._ev = events; self.switches = switches; self.recovery = False
    async def power_cycle(self):
        self.fw_events += [{"kind": k} for k in self._ev]
        if self.switches: self.banks.version, self.banks.pending = "1.1.0", None


class FakeBench:
    def __init__(self, acc): self.devices = {"serial-a": acc}; self.cmds = []; self.acc = acc
    async def ssh(self, cmd):
        self.cmds.append(cmd); await self.acc.power_cycle(); return 0, "done\n"


def run(acc, params):
    ctx = SimpleNamespace(bench=FakeBench(acc), emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, params)); return ctx, asyncio.run(blk.verify(ctx, params))


def test_stays_passes_when_the_stored_image_waits_and_the_device_says_no_permit():
    ctx, a = run(FakeAcc(), {"path": "power-cycle", "expect": "stays", "wait_s": 10})
    assert all(x.ok for x in a) and ctx.outputs["version_after"] == "1.0.0"


def test_stays_fails_when_the_stored_firmware_started_anyway():
    _, a = run(FakeAcc(switches=True, events=("reboot", "ready")), {"path": "power-cycle", "expect": "stays", "wait_s": 10})
    assert not all(x.ok for x in a)


def test_gpio_forced_goes_through_the_bmc_reset_line_without_asking_the_coordinator():
    acc = FakeAcc(); b = FakeBench(acc); ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    asyncio.run(blockmod.Impl().run(ctx, {"path": "gpio-forced", "expect": "stays", "wait_s": 10}))
    assert any("pulse_reset" in c for c in b.cmds) and not any("Decide" in c or "IssuePermit" in c for c in b.cmds)
