"""trust/quarantine-check logic against a fake bench."""
import asyncio, json
from pathlib import Path
from types import SimpleNamespace
import importlib.util

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("quarantine_block", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeBench:
    def __init__(self, names, verdict):
        self.names, self.verdict, self.calls, self.events = names, verdict, [], []
    async def ledger_lines(self):
        rows = [json.dumps({"type": "verdict", "body": {"kind": "attestation", "device": n}, "index": i}) for i, n in enumerate(self.names)]
        return rows + [json.dumps({"type": "hold_set", "body": {"hold": f"device-untrusted:{n}"}, "index": 50 + i}) for i, n in enumerate(self.names)]
    async def ssh(self, cmd): return 0, "1700000000\n"
    async def coord_call(self, method, sig="", *args):
        self.calls.append((method, args))
        if method == "Decide": return [[self.verdict, "rule-x", "text", 7]]
        if method == "PublicKey": return ["ab" * 32]
        if method == "ReleaseHold": return [[True, "ok", "released by 2 approvers", 9]]
        if method == "Holds": return [[f"device-untrusted:{n}" for n in self.names] if self.verdict == "deny" else []]
        return [True]
    def ssh_event(self, *a, **k): self.events.append((a, k))


def run(names, verdict, **params):
    p = {"action": "device.use", "device": "", "expect": "deny", "release_hold": False}
    p.update(params)
    ctx = SimpleNamespace(bench=FakeBench(names, verdict))
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_asks_about_the_device_of_the_latest_verdict():
    ctx, a = run(["1_9", "1_10"], "deny")
    assert ctx.outputs["device"] == "1_10" and all(x.ok for x in a)
    assert json.loads(ctx.bench.calls[0][1][1])["device"] == "1_10"


def test_expectation_mismatch_is_reported():
    ctx, a = run(["1_9"], "allow", expect="deny")
    assert not all(x.ok for x in a)


def test_no_verdict_at_all_asks_without_a_device():
    ctx, a = run([], "allow", expect="allow")
    assert ctx.outputs["device"] == "" and all(x.ok for x in a)


def test_release_happens_before_the_question():
    ctx, a = run(["1_9"], "allow", expect="allow", release_hold=True)
    assert [c[0] for c in ctx.bench.calls if c[0] != "PublicKey"][:2] == ["ReleaseHold", "Decide"]
    assert [c for c in ctx.bench.calls if c[0] == "ReleaseHold"][0][1][0] == "device-untrusted:1_9"
