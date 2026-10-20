"""trust/provision-anchors against a fake bench (listing text as `ls; sha256sum; cat` prints it)."""
import asyncio, json
from pathlib import Path
from types import SimpleNamespace
import importlib.util

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("anchors_block", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeBench:
    def __init__(self, listing, ledger): self.listing, self.ledger, self.events = listing, ledger, []
    async def ssh(self, cmd): return 0, self.listing
    async def ledger_lines(self): return self.ledger
    def ssh_event(self, *a, **k): self.events.append((a, k))


PROVISIONED = "test-ca.der\n---\n" + "ab" * 32 + "  /etc/sentinel/trust/anchors/test-ca.der\n---\n" + "cd" * 32 + "\n"


def run(listing, ledger, expect):
    ctx = SimpleNamespace(bench=FakeBench(listing, ledger)); p = {"expect": expect}
    blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_provisioned_bmc():
    rv = [json.dumps({"type": "refvals_loaded", "body": {"sha256": "ef" * 32}})]
    ctx, a = run(PROVISIONED, rv, "provisioned")
    assert ctx.outputs["refvals_loaded"] and len(ctx.outputs["anchors"]) == 1 and all(x.ok for x in a)


def test_unprovisioned_bmc_is_reported_as_such():
    ctx, a = run("---\n---\n", [], "none")
    assert not ctx.outputs["anchors"] and all(x.ok for x in a)
    ctx2, a2 = run("---\n---\n", [], "provisioned")
    assert not all(x.ok for x in a2)
