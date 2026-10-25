"""lifecycle/bmc-self-update — unit tests without a BMC: the pure parts (verify rules, timestamps) and the refusal path (no restart when the Coordinator defers)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("lifecycle_bmc_self_update", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def verify(outputs, **params):
    p = {"prepare": True, "leak_at_s": 20, **params}
    ctx = SimpleNamespace(outputs=outputs)
    return asyncio.run(blockmod.Impl().verify(ctx, p))


GOOD = dict(model=True, prepared=True, prepare_verdict="allow", rack_armed=True, max_temp_c=55.2, host_tripped=False, work_done_s=300.0, alarm_after_s=30.5, caught_up=True,
            caught_up_events=2, leak_injected=True, hold_set=True, leak_response_s=3, events_lost=0, power_off_delivered=True, redfish_dark_s=100.0)


def test_parse_ts_reads_ledger_timestamps():
    assert blockmod.parse_ts("2026-10-21T10:00:05Z") - blockmod.parse_ts("2026-10-21T10:00:00Z") == 5


def test_a_good_prepared_run_passes_every_check():
    assert all(a.ok for a in verify(dict(GOOD)))


def test_each_pass_criterion_can_fail_on_its_own():
    for k, v, word in (("max_temp_c", 70.0, "70 C"), ("host_tripped", True, "work"), ("alarm_after_s", 36, "35 s"), ("caught_up", False, "caught up"),
                       ("leak_response_s", 11, "10 s"), ("hold_set", False, "answered"), ("events_lost", 1, "lost"), ("power_off_delivered", False, "power-off")):
        bad = [a for a in verify({**GOOD, k: v}) if not a.ok]
        assert bad and any(word in a.name for a in bad), (k, [a.name for a in bad])


def test_the_classic_run_is_only_measured():
    a = verify({**GOOD, "prepared": False, "host_tripped": True, "max_temp_c": 70.0}, prepare=False)
    assert all(x.ok for x in a)


def test_a_deferred_restart_does_not_reboot():
    class Thermal:
        def state(self): return {"plant": {"max_temp_c": 40.0}, "host": {"tripped": False, "work_done_s": 1.0}}
    class Cdu:
        class cdu: log = []
    class Bench:
        thermal, cdu = Thermal(), Cdu()
        rebooted = False
        class conn:
            @staticmethod
            async def run(*a, **k): Bench.rebooted = True
        probes = []
        async def coord_call(self, m, sig="", *a): return [["defer", "leak-blocks-bmc-restart", "held", -1, False, "", 5]]   # like busctl: one row
    b = Bench(); ctx = SimpleNamespace(bench=b, emit=Events(), outputs={})
    out = asyncio.run(blockmod.Impl().run(ctx, {"prepare": True, "reason": "x", "leak_at_s": 20, "timeout_s": 60, "settle_s": 0}))
    assert out["prepare_verdict"] == "defer" and not out["prepared"] and not Bench.rebooted
    assert all(e.get("status", "ok") in ("ok", "fail", "skipped") for e in ctx.emit), "the trace accepts only ok, fail or skipped"
