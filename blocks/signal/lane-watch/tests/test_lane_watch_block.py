"""signal/lane-watch - unit test with a fake bench: start writes the config and starts the unit; check reads the recovery from the ledger lines."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("signal_lane_watch", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, ledger="", active="active"): self.ledger, self.active, self.cmds = ledger, active, []
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        if "systemctl restart sentinel-lane-watch" in cmd: return 0, self.active + "\n"
        if "lane_recover" in cmd: return 0, self.ledger
        return 0, ""


def run(bench, **params):
    p = {"mode": "start", "lane": "i2c", "wait_s": 5, "max_outage_s": 60, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events()); blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_start_writes_the_config_line_for_the_lane_and_starts_the_unit():
    b = FakeBench()
    ctx, a = run(b, mode="start", lane="i2c-b")
    assert "i2c-b mctpi2c9 0x21" in b.cmds[0] and all(x.ok for x in a)


def test_start_fails_when_the_unit_is_not_active():
    b = FakeBench(active="inactive")
    try: run(b, mode="start")
    except RuntimeError as e: assert "did not start" in str(e)
    else: raise AssertionError("expected an error")


def test_check_reads_the_recovery_entry():
    line = json.dumps({"type": "lane_recovered", "body": {"lane": "i2c", "old_eid": 9, "new_eid": 9, "outage_s": 22}})
    ctx, a = run(FakeBench(ledger=line + "\n"), mode="check")
    assert ctx.outputs["recovered"] and ctx.outputs["outage_s"] == 22 and all(x.ok for x in a)


def test_check_fails_when_nothing_is_recorded_or_the_outage_is_too_long(monkeypatch):
    async def fast(_): return None
    monkeypatch.setattr(blockmod.asyncio, "sleep", fast)
    ctx, a = run(FakeBench(ledger=""), mode="check", wait_s=3)
    assert not ctx.outputs["recovered"] and not all(x.ok for x in a)
    line = json.dumps({"type": "lane_recovered", "body": {"lane": "i2c", "old_eid": 9, "new_eid": 9, "outage_s": 90}})
    ctx, a = run(FakeBench(ledger=line), mode="check", max_outage_s=1)
    assert all(x.ok for x in a), "found at once: well inside the limit even though the BMC counted a long outage"
    ctx.outputs["seconds_to_recover"] = 75
    a = asyncio.run(blockmod.Impl().verify(ctx, {"mode": "check", "lane": "i2c", "wait_s": 5, "max_outage_s": 60}))
    assert any(not x.ok and "within" in x.name for x in a)
