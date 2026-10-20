"""trust/component-integrity-in-redfish: reports an empty page honestly and fails only when asked to."""
import asyncio
from pathlib import Path
from types import SimpleNamespace
import importlib.util

P = Path(__file__).resolve().parents[1] / "block.py"
spec = importlib.util.spec_from_file_location("ci_block", P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class FakeRedfish:
    def __init__(self, pages): self.pages = pages
    async def get(self, uri): return self.pages.get(uri, {"status": 404, "body": {}})


class FakeBench:
    def __init__(self, pages): self.redfish, self.events = FakeRedfish(pages), []
    def ssh_event(self, *a, **k): self.events.append((a, k))


def run(pages, **params):
    p = {"require": False, "expect_status": ""}; p.update(params)
    ctx = SimpleNamespace(bench=FakeBench(pages)); blk = m.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, asyncio.run(blk.verify(ctx, p))


def test_empty_collection_is_reported_not_hidden_and_passes_unless_required():
    pages = {"/redfish/v1/ComponentIntegrity": {"status": 200, "body": {"Members": []}}}
    ctx, a = run(pages)
    assert ctx.outputs["members"] == [] and all(x.ok for x in a)
    assert "empty" in ctx.bench.events[0][0][1].lower()
    ctx, a = run(pages, require=True)
    assert not all(x.ok for x in a)


def test_entry_with_status():
    pages = {"/redfish/v1/ComponentIntegrity": {"status": 200, "body": {"Members": [{"@odata.id": "/redfish/v1/ComponentIntegrity/1_9"}]}},
             "/redfish/v1/ComponentIntegrity/1_9": {"status": 200, "body": {"SPDM": {"IdentityAuthentication": {"ResponderAuthentication": {"VerificationStatus": "Success"}}}}}}
    ctx, a = run(pages, require=True, expect_status="Success")
    assert ctx.outputs["statuses"] == ["Success"] and all(x.ok for x in a)
