"""shield/first-login — unit test against a fake bench (the live proof is story E17a)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("first_login_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


class Redfish:
    def __init__(self, forced):
        self.forced, self.changed = forced, False
        self.client = SimpleNamespace(patch=self.patch)
    async def get(self, uri):
        if uri.endswith("/root"): return {"status": 200, "body": {"PasswordChangeRequired": self.forced and not self.changed}}
        if self.forced and not self.changed: return {"status": 403, "body": {"error": {"@Message.ExtendedInfo": [{"MessageId": "Base.1.19.PasswordChangeRequired"}]}}}
        return {"status": 200, "body": {}}
    async def patch(self, uri, json):
        self.changed = True; return SimpleNamespace(status_code=200)


class Bench:
    def __init__(self, forced): self.redfish, self.conn, self.pw, self.sunk = Redfish(forced), None, None, []
    def use_password(self, p): self.pw = p
    async def open_ssh_probes(self): self.conn = object()
    def sink(self, r): self.sunk.append(r)


def run(forced, params):
    b = Bench(forced); em = Events()
    ctx = SimpleNamespace(bench=b, emit=em, outputs={})
    p = {"expect_forced": True, "change": True, "new_password": "x", **params}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return b, em, ctx.outputs, asyncio.run(blk.verify(ctx, p))


def test_hardened_behaviour_forced_then_works_and_ssh_reopened():
    b, em, o, a = run(True, {})
    assert all(x.ok for x in a) and b.pw == "x" and b.conn is not None and o["message_id"].endswith("PasswordChangeRequired")


def test_default_behaviour_is_reported_as_the_finding_when_not_expected_forced():
    b, em, o, a = run(False, {"expect_forced": False})
    assert all(x.ok for x in a) and em[0]["status"] == "fail" and b.pw is None


def test_wrong_expectation_fails():
    b, em, o, a = run(False, {"expect_forced": True})
    assert not all(x.ok for x in a)
