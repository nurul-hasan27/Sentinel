"""lifecycle/activate — unit test with a fake BMC and a fake device (the live proof is stories E20, E21, E22, E22c)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_activate", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)
_real_sleep = asyncio.sleep
m.asyncio = SimpleNamespace(sleep=lambda s: _real_sleep(0))


class Banks:
    def __init__(self): self.version = "1.0.0"


class Device:
    def __init__(self, after, events): self.banks, self.fw_events, self._after, self._events = Banks(), [], after, events


async def _no_ledger():
    return []


def run(rc, events, after, expect):
    dev = Device(after, events)
    async def ssh(cmd):
        if rc == 0:
            dev.fw_events += events; dev.banks.version = after
        return 0, f"...\nEXIT={rc}\n"
    ctx = SimpleNamespace(bench=SimpleNamespace(devices={"a": dev}, accel=None, ssh=ssh, ledger_lines=_no_ledger), emit=lambda **k: None, outputs={})
    p = {"expect": expect, "wait_s": 5}
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx.outputs, asyncio.run(blk.verify(ctx, p))


READY = {"kind": "ready", "dark_measured_s": 3.0}
REBOOT = {"kind": "reboot", "to": "1.1.0"}


def test_reset_switches_the_firmware():
    o, a = run(0, [REBOOT, READY], "1.1.0", "reset")
    assert o["reset"] and o["dark_s"] == 3.0 and o["rebooted_to"] == "1.1.0" and all(x.ok for x in a)


def test_refused_means_exit_3_and_no_restart():
    o, a = run(3, [], "1.0.0", "refused")
    assert o["exit_code"] == 3 and not o["reset"] and all(x.ok for x in a)
    o, a = run(0, [REBOOT, READY], "1.1.0", "refused")
    assert not all(x.ok for x in a)


def test_stays_and_heals_are_told_apart():
    o, a = run(0, [{"kind": "refused"}, REBOOT, READY], "1.0.0", "stays")
    assert all(x.ok for x in a)
    o, a = run(0, [{"kind": "healed"}, REBOOT, READY], "1.0.0", "stays")
    assert not all(x.ok for x in a)
