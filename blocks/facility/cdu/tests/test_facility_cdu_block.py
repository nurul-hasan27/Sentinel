"""facility/cdu — unit tests against a fake bench (the live proof is the story named in the block README)."""
import asyncio, importlib.util, json
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("facility_cdu", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(bench, params, events=None):
    emitted = Events()
    ctx = SimpleNamespace(bench=bench, emit=emitted, emitter=SimpleNamespace(events=events or []), run_dir=Path("/tmp"), outputs={})
    blk = blockmod.Impl()
    asyncio.run(blk.setup(ctx, params))
    ctx.outputs = asyncio.run(blk.run(ctx, params))
    return ctx, emitted, asyncio.run(blk.verify(ctx, params))


class Srv:
    port = 8070
    cdu = None


def test_attach_reports_healthy_unit_with_open_valve(monkeypatch):
    seen = {}
    monkeypatch.setattr(blockmod, "_get", lambda port, path: {"Status": {"Health": "OK"}} if "CDUs" in path else {"SetPoint": 100})
    b = SimpleNamespace(start_cdu=lambda pumps, port: seen.update(pumps=pumps, port=port) or Srv())
    ctx, em, a = run(b, {"pumps": 2, "port": 8070})
    assert seen == {"pumps": 2, "port": 8070} and all(x.ok for x in a)
    assert "simulator" in em[0]["title_plain"].lower()


def test_unhealthy_or_closed_unit_fails_the_checks(monkeypatch):
    monkeypatch.setattr(blockmod, "_get", lambda port, path: {"Status": {"Health": "Critical"}} if "CDUs" in path else {"SetPoint": 0})
    ctx, em, a = run(SimpleNamespace(start_cdu=lambda pumps, port: Srv()), {"pumps": 2, "port": 8070})
    assert [x.ok for x in a] == [False, False]
