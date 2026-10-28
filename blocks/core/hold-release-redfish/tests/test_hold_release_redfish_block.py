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
