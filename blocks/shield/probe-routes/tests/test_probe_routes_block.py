"""shield/probe-routes — unit test against a fake bench with the real prober patched out (the live proof is story E15)."""
import asyncio, importlib.util, json, sys, tempfile
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("probe_routes_block", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)
from sentinel.shield import prober


class Events(list):
    def __call__(self, **k): self.append(k)


def fake_report(findings):
    rep = prober.Report(); rep.checked = 900; rep.findings = findings; rep.by_identity = {i: {"allowed": 1, "denied": 1, "findings": 0} for i in prober.IDENTITIES}
    return rep


def run(monkeypatch, findings, params=None):
    async def sweep(*a, **k): return fake_report(findings)
    monkeypatch.setattr(blockmod.prober, "sweep", sweep)
    monkeypatch.setattr(blockmod, "source_dir", lambda: Path("/nonexistent"))
    monkeypatch.setattr(blockmod.routetable, "build", lambda d: {"routes": [{"route": "/a", "methods": ["GET"]}], "registry_symbols": 1})
    sunk = []
    b = SimpleNamespace(c={"https_port": 1, "bmc_user": "u", "bmc_password": "p"}, sink=sunk.append)
    d = Path(tempfile.mkdtemp())
    ctx = SimpleNamespace(bench=b, emit=Events(), run_dir=d, outputs={})
    p = {"only": "", "max_open": 0, "max_unexpected": 0, "concurrency": 4, **(params or {})}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p))
    return ctx, sunk, asyncio.run(blk.verify(ctx, p))


def test_clean_sweep_passes_and_writes_the_report_files(monkeypatch):
    ctx, sunk, a = run(monkeypatch, [])
    assert all(x.ok for x in a) and (ctx.run_dir / "route-sweep.txt").exists() and (ctx.run_dir / "route-table.json").exists()
    assert len(sunk) == 4, "one summary event per identity"


def test_an_open_route_fails_the_check_and_is_shown_as_a_surprise(monkeypatch):
    f = prober.Finding("/redfish/v1/Systems/", "GET", "Anonymous", "deny (401)", 200, "OPEN", "x.hpp:1")
    ctx, sunk, a = run(monkeypatch, [f])
    assert not all(x.ok for x in a) and ctx.outputs["open_routes"] == 1
    assert any(s["event"]["status"] == "fail" and "SURPRISE" in s["event"]["title_plain"] for s in sunk if "event" in s and "finding" in s["ref"])


def test_a_known_difference_is_explained_not_a_failure(monkeypatch):
    f = prober.Finding("/r", "GET", "ReadOnly", "allow", 403, "over-restricted", "y.hpp:2", known="own account only")
    ctx, sunk, a = run(monkeypatch, [f])
    assert all(x.ok for x in a) and ctx.outputs["explained"] == 1 and ctx.outputs["unexpected"] == 0
