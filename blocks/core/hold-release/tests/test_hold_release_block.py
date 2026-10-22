"""core/hold-release — unit test with a fake bench: what is asked and what is asserted."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("core_hold_release", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, accept=True, holds=("leak-critical",)):
        self.accept, self.holds, self.calls, self.events = accept, list(holds), [], []
    async def ledger_lines(self): return [json.dumps({"index": 4, "type": "hold_set", "body": {"hold": "leak-critical"}})]
    async def ssh(self, cmd): return 0, "1700000000\n"
    async def coord_call(self, method, sig="", *args):
        self.calls.append((method, args))
        if method == "PublicKey": return ["ab" * 32]
        if method == "ReleaseHold":
            apps = json.loads(args[1])
            if self.accept and len(apps) >= 2: self.holds = [h for h in self.holds if h != args[0]]; return [[True, "ok", "released", 11]]
            return [[False, "too-few", "needs 2", 12]]
        return [self.holds]
    def ssh_event(self, *a, **k): self.events.append((a, k))


def run(bench, **params):
    p = {"hold": "leak-critical", "form": "valid", "expect": "released", "expect_reason": "", **params}
    ctx = SimpleNamespace(bench=bench, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_a_valid_release_sends_two_signed_approvals_of_different_people():
    b = FakeBench(); ctx, a = run(b)
    apps = json.loads([c for c in b.calls if c[0] == "ReleaseHold"][0][1][1])
    assert len(apps) == 2 and len({x["approver"] for x in apps}) == 2 and all(len(x["signature"]) == 128 for x in apps)
    assert all(x.ok for x in a) and ctx.outputs["approvers"]


def test_no_approvals_is_refused_and_the_hold_stays():
    b = FakeBench(); ctx, a = run(b, form="no-approvals", expect="refused", expect_reason="too-few")
    assert json.loads([c for c in b.calls if c[0] == "ReleaseHold"][0][1][1]) == [] and all(x.ok for x in a) and "leak-critical" in ctx.outputs["holds_after"]


def test_the_block_fails_if_a_wrong_release_is_accepted():
    ctx, a = run(FakeBench(), form="same-person", expect="refused")
    assert not all(x.ok for x in a)
