"""core/hold-release-redfish - unit tests: reply parsing and the direct-call check with a fake bench."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("core_hrr", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def test_parse_dbus_reply_with_and_without_users():
    r = blockmod.parse_dbus('(bssta?) true "ok" "released by two different logged-in users" 14 2 "alice" "bob"'.replace("(bssta?)", "(bsstas)"))
    assert r == (True, "ok", "released by two different logged-in users", ["alice", "bob"])
    r = blockmod.parse_dbus('(bsstas) false "caller-not-bmcweb" "this method only accepts the Redfish service" 7 0')
    assert r[0] is False and r[1] == "caller-not-bmcweb" and r[3] == []
    assert blockmod.parse_dbus("Call failed: something") is None


class FakeBench:
    def __init__(self, reply): self.reply = reply
    async def ssh(self, cmd): return 0, self.reply


def run_direct(reply, **params):
    p = {"action": "direct", "user": "alice", "hold": "leak-critical", "expect_reason": "", "expect_released": False, "expect_http": 200, **params}
    ctx = SimpleNamespace(bench=FakeBench(reply), emit=Events()); blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, p))
    return asyncio.run(blk.verify(ctx, p))


def test_direct_call_must_be_refused_as_not_bmcweb():
    assert all(x.ok for x in run_direct('(bsstas) false "caller-not-bmcweb" "x" 7 0'))
    assert not all(x.ok for x in run_direct('(bsstas) true "ok" "x" 7 2 "alice" "bob"'))
    assert not all(x.ok for x in run_direct("Call failed"))


def test_ledger_approvers_read_from_the_newest_hold_released_line():
    line = '{"body":{"approvers":[{"role":"Operator","user":"alice"},{"role":"Administrator","user":"bob"}],"hold":"leak-critical"},"type":"hold_released"}'
    assert blockmod.ledger_approvers(line) == ["alice:Operator", "bob:Administrator"]
    assert blockmod.ledger_approvers("") == [] and blockmod.ledger_approvers("not json") == []


def verdict_approve(outputs, **params):
    p = {"action": "approve", "user": "bob", "hold": "leak-critical", "expect_reason": "ok", "expect_released": True, "expect_http": 200, "expect_approvers": [], **params}
    return asyncio.run(blockmod.Impl().verify(SimpleNamespace(outputs=outputs), p))


def test_release_must_name_each_approver_and_role_in_the_ledger():
    o = {"action": "approve", "user": "bob", "http": 200, "released": True, "reason": "ok", "approved_by": ["alice", "bob"], "users_created": [], "ledger_approvers": ["alice:Operator", "bob:Administrator"]}
    want = ["alice:Operator", "bob:Administrator"]
    assert all(x.ok for x in verdict_approve(o, expect_approvers=want))
    assert not all(x.ok for x in verdict_approve({**o, "ledger_approvers": ["alice:Operator"]}, expect_approvers=want))
    assert not all(x.ok for x in verdict_approve({**o, "ledger_approvers": ["alice:Administrator", "bob:Administrator"]}, expect_approvers=want))
    assert not all(x.ok for x in verdict_approve({**o, "ledger_approvers": None}, expect_approvers=want))
