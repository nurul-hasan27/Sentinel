"""observe/metrics-check - unit test with a fake BMC shell that returns a real rendered page."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("observe_metrics_check", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)

PAGE = """# TYPE sentinel_ledger_entries gauge
# HELP sentinel_ledger_entries lines
sentinel_ledger_entries 120
# TYPE sentinel_decisions counter
# HELP sentinel_decisions d
sentinel_decisions_total{verdict="allow"} 3
# TYPE sentinel_holds_open gauge
# HELP sentinel_holds_open h
sentinel_holds_open 1
# TYPE sentinel_witness_state gauge
# HELP sentinel_witness_state w
sentinel_witness_state{state="ok"} 1
# TYPE sentinel_cdu_reachable gauge
# HELP sentinel_cdu_reachable c
sentinel_cdu_reachable 1
# TYPE sentinel_power_model_reachable gauge
# HELP sentinel_power_model_reachable p
sentinel_power_model_reachable 1
# TYPE sentinel_power_energy_joules counter
# UNIT sentinel_power_energy_joules joules
# HELP sentinel_power_energy_joules e
sentinel_power_energy_joules_total 5000.0
# TYPE sentinel_exporter_scrape_duration_seconds gauge
# UNIT sentinel_exporter_scrape_duration_seconds seconds
# HELP sentinel_exporter_scrape_duration_seconds s
sentinel_exporter_scrape_duration_seconds 0.01
# EOF
"""
HEADERS = "  HTTP/1.1 200 OK\n  Content-Type: application/openmetrics-text; version=1.0.0; charset=utf-8\n  Content-Length: 1000\n  Connection: close\n\n"


class Events(list):
    def __call__(self, **k): self.append(k)


class FakeBench:
    def __init__(self, page=HEADERS + PAGE, netstat="/proc/net/tcp:   0: 0100007F:238D 00000000:0000 0A 00000000:00000000", holds='as 1 "leak-critical"', ledger="125"):
        self.page, self.netstat, self.holds, self.ledger = page, netstat, holds, ledger
    async def ssh(self, cmd):
        if "/dev/tcp" in cmd: return 0, self.page
        if "/proc/net/tcp" in cmd: return 0, self.netstat
        if "Holds" in cmd: return 0, self.holds
        if "wc -l" in cmd: return 0, self.ledger + "\n"
        return 0, ""


def run(**kw):
    p = {"expect_families": ["sentinel_ledger_entries", "sentinel_decisions", "sentinel_holds_open", "sentinel_witness_state", "sentinel_cdu_reachable", "sentinel_power_model_reachable", "sentinel_exporter_scrape_duration_seconds"],
         "expect_bind": "loopback", "compare_holds": True, "validators": ["prometheus_client", "promtool"]}
    p.update({k: v for k, v in kw.items() if k in p})
    b = FakeBench(**{k: v for k, v in kw.items() if k not in p})
    ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_a_good_page_passes_every_check():
    ctx, a = run()
    assert ctx.outputs["bind"] == "loopback" and ctx.outputs["energy_joules"] == 5000.0 and all(x.ok for x in a), [x.name for x in a if not x.ok]


def test_a_network_bind_fails_the_loopback_expectation_and_passes_the_any_expectation():
    ctx, a = run(netstat="/proc/net/tcp:   0: 00000000:238D 00000000:0000 0A 00000000:00000000")
    assert any((not x.ok) and "BMC itself" in x.name for x in a)
    ctx, a = run(netstat="/proc/net/tcp:   0: 00000000:238D 00000000:0000 0A 00000000:00000000", expect_bind="any")
    assert all(x.ok for x in a)


def test_holds_that_disagree_with_the_coordinator_fail():
    ctx, a = run(holds="as 0")
    assert any((not x.ok) and "holds" in x.name for x in a)


def test_a_page_the_reference_parser_rejects_is_an_error():
    import pytest
    with pytest.raises(ValueError):
        run(page=HEADERS + PAGE.replace("sentinel_holds_open 1", "sentinel_holds_open one"))


def test_a_missing_page_is_reported_with_the_service_state():
    try:
        run(page="bash: connect: Connection refused")
        assert False
    except RuntimeError as e:
        assert "no metrics page" in str(e)


def test_listen_scope_reads_the_proc_table():
    f = blockmod.listen_scope
    assert f("") == "none"
    assert f("a: 0:  0100007F:238D 00000000:0000 0A x") == "loopback"
    assert f("a: 0:  0100007F:238D 00000000:0000 0A x\na: 1: 00000000:238D 00000000:0000 0A x") == "any"
    assert f("a: 0:  0100007F:238D 0100007F:9999 01 x") == "none"        # an established connection is not a listener


# --- P09 deviations 14: three independent checkers ------------------------------------------------------------------
import shutil, sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "orchestrator"))
from sentinel import metrics_validate as MV  # noqa: E402

# A page the real exporter rendered on the Mac from the ledger saved in evidence/P09/final/bad-night-in-the-rack-run1 (bench/metrics-pages.sh)
REAL = (Path(__file__).parent / "fixtures" / "exporter-page-bad-night.prom").read_text()
need_all = pytest.mark.skipif(not (shutil.which("promtool") and MV.OM_VALIDATOR.exists()), reason="promtool and bench/build-om-validator.sh output needed")


@need_all
def test_a_real_exporter_page_passes_all_three_checkers_in_the_block():
    ctx, a = run(page=HEADERS + REAL, holds='as 2 "leak-critical" "device-untrusted:1_9"', ledger="27", validators=["prometheus_client", "promtool", "openmetrics"],
                 expect_families=["sentinel_ledger_entries", "sentinel_decisions", "sentinel_holds_open", "sentinel_witness_state"])
    bad = [(x.name, x.detail) for x in a if not x.ok]
    assert not bad, bad
    assert {c["checker"] for c in ctx.outputs["checks"] if c["ran"] and c["ok"]} == {"promtool check metrics", "OpenMetrics validator", "prometheus_client OpenMetrics parser"}


@need_all
def test_a_broken_page_is_refused_by_all_three_checkers():
    v = MV.validate_page(MV.broken_variant(REAL))
    assert all(x.ran and not x.ok for x in v), [(x.checker, x.detail) for x in v]


@need_all
def test_an_empty_family_followed_by_another_is_refused_by_the_openmetrics_validator_only():
    """The finding behind the exporter fix: the spec allows it (OpenMetrics 1.0, MetricFamily MAY have zero Metrics), the Go validator does not."""
    page = "# TYPE a gauge\n# HELP a h\n# TYPE b gauge\n# HELP b h\nb 1\n# EOF\n"
    v = {x.checker: x for x in MV.validate_page(page)}
    assert not v["OpenMetrics validator"].ok and v["prometheus_client OpenMetrics parser"].ok


def test_a_checker_that_is_not_installed_is_not_counted_as_passed(monkeypatch):
    monkeypatch.setattr(MV.shutil, "which", lambda _: None)
    ctx, a = run(validators=["prometheus_client", "promtool"])
    x = next(x for x in a if x.name.startswith("promtool"))
    assert not x.ok and "not run" in x.detail
