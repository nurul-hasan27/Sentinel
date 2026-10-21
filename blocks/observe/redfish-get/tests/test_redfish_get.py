"""observe/redfish-get — unit test against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, itertools
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("redfish_get", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, **ctx_extra):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=ctx_extra.get("events", [])), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))

class Redfish:
    def __init__(self, status): self.status = status
    async def get(self, uri): return {"status": self.status, "latency_ms": 12, "body": {"Name": "Root Service"} if self.status == 200 else {}}


def test_2xx_passes_and_reports_name():
    ctx, em, a = run(SimpleNamespace(redfish=Redfish(200)), {"uri": "/redfish/v1"})
    assert ctx.outputs == {"http_status": 200, "latency_ms": 12, "name": "Root Service"} and all(x.ok for x in a)


def test_404_fails_the_assertion():
    ctx, em, a = run(SimpleNamespace(redfish=Redfish(404)), {"uri": "/nope"})
    assert not all(x.ok for x in a) and "404" in a[0].detail
