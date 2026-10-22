"""core/witness-check — unit test with a fake bench and a real witness object."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("core_witness_check", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeWitness:
    def __init__(self, alarms=(), silent=False, size=30): self.al, self.silent, self.size, self.acked = list(alarms), silent, size, 0
    def state(self): return {"size": self.size, "alarms": [{"kind": k} for k in self.al], "silent": self.silent, "tamper": bool(self.al)}
    def ack(self): self.al.clear(); self.acked += 1


class FakeBench:
    def __init__(self, w): self.witness, self.cmds = w, []
    async def ssh(self, cmd): self.cmds.append(cmd); return 0, "35\n"


def run(bench, **params):
    p = {"action": "restart", "expect": "ok", "wait_s": 5, "silence_s": 25, **params}
    ctx = SimpleNamespace(bench=bench, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_a_restart_with_no_alarm_passes_ok():
    b = FakeBench(FakeWitness()); ctx, a = run(b)
    assert all(x.ok for x in a) and any("systemctl restart" in c for c in b.cmds)


def test_delete_ledger_stops_removes_and_starts_and_expects_the_alarm():
    b = FakeBench(FakeWitness(alarms=["rollback"])); ctx, a = run(b, action="delete-ledger", expect="tamper:rollback")
    assert all(x.ok for x in a) and any("rm -f /var/lib/sentinel/ledger.jsonl" in c for c in b.cmds)


def test_it_fails_when_the_witness_does_not_notice():
    ctx, a = run(FakeBench(FakeWitness()), action="delete-ledger", expect="tamper:rollback", wait_s=2)
    assert not all(x.ok for x in a)


def test_acknowledge_clears_and_expects_clear():
    w = FakeWitness(alarms=["rollback"]); ctx, a = run(FakeBench(w), action="acknowledge", expect="clear")
    assert w.acked == 1 and all(x.ok for x in a)


def test_truncate_counts_lines_itself_because_the_bmc_shell_has_no_negative_head():
    class Shrinking(FakeBench):
        sizes = iter(["30\n", "20\n", "20\n"])
        async def ssh(self, cmd):
            self.cmds.append(cmd); return 0, next(self.sizes, "20\n") if "wc -l <" in cmd and "head" not in cmd else "30\n"
    b = Shrinking(FakeWitness(alarms=["rollback"]))
    ctx, a = run(b, action="truncate", expect="tamper:rollback")
    cut = [c for c in b.cmds if "head" in c][0]
    assert "head -n -" not in cut and "$((n-10))" in cut
