"""lifecycle/heal-check — unit test with a fake BMC that recovers on the second look."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_heal_check", _P); m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m)
_real_sleep = asyncio.sleep
m.asyncio = SimpleNamespace(sleep=lambda s: _real_sleep(0))       # the block sees a clock that does not wait


class Bmc:
    def __init__(self, recover=True): self.n, self.recover, self.cmds = 0, recover, []
    async def ssh(self, cmd):
        self.cmds.append(cmd)
        if cmd.startswith("wc -l"): return 0, "5\n"
        if "is-active" in cmd: self.n += 1; return 0, ("active\n" if self.recover and self.n >= 2 else "failed\n")
        if "sha256sum -c" in cmd: return 0, "4\n0\n"
        if "grep -c config_restored" in cmd or "grep -c service_healed" in cmd: return 0, "1\n"
        return 0, ""
    async def ledger_lines(self):
        return [json.dumps({"index": i, "type": t, "body": {}}) for i, t in enumerate(["x"] * 4 + ["daemon_started", "config_restored", "daemon_started"])]


def run(target, recover=True):
    ctx = SimpleNamespace(bench=Bmc(recover), emit=lambda **k: None, outputs={})
    p = {"target": target, "wait_s": 10}
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_rules_file_breaks_the_file_and_expects_config_restored():
    ctx, a = run("rules-file")
    assert any("not json" in c for c in ctx.bench.cmds) and ctx.outputs["recovered"] and all(x.ok for x in a)


def test_no_recovery_fails_the_check():
    ctx, a = run("coordinator-killed", recover=False)
    assert not ctx.outputs["recovered"] and not all(x.ok for x in a)
