"""test_thermal.py — the thermal plant and the pretend host: the fixed numbers of the plan hold, the host watchdog does what it says, and the HTTP front works.
Plain English: with the fans stopped the rack warms 0.5 C every second and reaches 70 C after 60 s; with full fans it settles at 55 C; a silent BMC leads to the
host's alarm after exactly the set time and to full fans. A model of ours. Docs: docs/phases/P07a-closure-and-bmc-update/PLAN.md section 4."""
import json, urllib.request
import pytest
from thermal.plant import ThermalPlant
from thermal.host import HostEmu
from thermal.server import ThermalService


def run(plant, host, seconds, answers, dt=0.5):
    n = int(seconds / dt)
    for _ in range(n):
        plant.step(dt); host.tick(dt, answers(plant.t))


def test_fans_stopped_warm_half_a_degree_a_second_and_hit_70_after_60_seconds():
    p = ThermalPlant(on_bmc_loss="stop"); p.fan_duty = 0
    for _ in range(120): p.step(0.5)                                         # 60 s
    assert p.temp_c == pytest.approx(70.0, abs=0.01) and p.limit_reached_at == pytest.approx(60.0, abs=0.5)


def test_full_fans_settle_at_55_c_and_never_exceed_the_start_temperature_by_much():
    p = ThermalPlant(); p.fan_duty = 100
    for _ in range(4000): p.step(0.5)                                        # a long time
    assert p.temp_c == pytest.approx(55.0, abs=0.3) and p.max_temp_c < 56 and p.limit_reached_at is None


def test_a_failed_pump_makes_the_same_fans_less_effective():
    a, b = ThermalPlant(), ThermalPlant(); a.fan_duty = b.fan_duty = 100; b.pumps_ok = 0.0
    for _ in range(4000): a.step(0.5); b.step(0.5)
    assert b.temp_c > a.temp_c + 10


@pytest.mark.parametrize("mode,expected", [("stop", 0.0), ("hold", 60.0), ("full", 100.0)])
def test_the_board_behaviour_while_the_bmc_is_gone_is_a_setting(mode, expected):
    p = ThermalPlant(on_bmc_loss=mode); p.set_bmc_alive(False)
    assert p.effective_duty() == expected
    p.set_bmc_alive(True); assert p.effective_duty() == 60.0


def test_without_the_watchdog_a_long_silence_ends_in_the_thermal_trip_and_lost_work():
    p = ThermalPlant(on_bmc_loss="stop"); h = HostEmu(p); p.fan_duty = 60
    run(p, h, 120, lambda t: t < 5)                                            # the BMC is gone from t = 5 s on
    assert h.snapshot()["tripped"] and p.max_temp_c >= 70 and h.work_done < 120


def test_with_the_watchdog_the_alarm_comes_after_the_set_time_and_the_rack_never_reaches_the_limit():
    p = ThermalPlant(on_bmc_loss="stop"); h = HostEmu(p); p.set_fan_duty(100); h.arm(30)
    run(p, h, 200, lambda t: t < 5 or t > 150)                                  # silent from 5 s to 150 s, then back
    s = h.snapshot()
    assert not s["tripped"] and p.max_temp_c < 70 and s["work_done_s"] >= 195
    assert len(s["alarms"]) == 1 and 29.5 <= s["alarms"][0]["after_s"] <= 30.5
    assert p.bmc_alive and p.host_override                                     # the host holds the safe duty until the BMC commands the fans itself
    p.set_fan_duty(70); assert not p.host_override


def test_a_short_silence_under_the_limit_raises_no_alarm():
    p = ThermalPlant(on_bmc_loss="stop"); h = HostEmu(p); h.arm(30)
    run(p, h, 100, lambda t: not (10 < t < 30))                                 # 20 s of silence
    assert h.snapshot()["alarms"] == [] and not p.host_override


def test_a_disarmed_watchdog_does_nothing():
    p = ThermalPlant(); h = HostEmu(p); h.arm(30); h.disarm()
    run(p, h, 60, lambda t: False)
    assert h.snapshot()["alarms"] == []


def test_the_http_front_sets_the_fans_prepares_the_window_and_rejects_bad_input():
    svc = ThermalService(bmc_probe=lambda: True, step_s=0.05, host="127.0.0.1", port=0).start()
    try:
        base = f"http://127.0.0.1:{svc.port}"
        def post(path, obj, raw=None):
            req = urllib.request.Request(base + path, data=raw if raw is not None else json.dumps(obj).encode(), method="POST")
            try:
                with urllib.request.urlopen(req, timeout=3) as r: return r.status, json.loads(r.read())
            except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
        assert post("/fans", {"duty": 80})[1]["plant"]["fan_duty_commanded"] == 80
        st = post("/prepare", {"duty": 100, "watchdog_s": 12})[1]
        assert st["plant"]["fan_duty_commanded"] == 100 and st["host"]["armed"] and st["host"]["limit_s"] == 12
        assert post("/fans", {"duty": 300})[0] == 400 and post("/fans", {})[0] == 400 and post("/fans", None, raw=b"{{{")[0] == 400
        assert post("/nope", {})[0] == 404
        with urllib.request.urlopen(base + "/state", timeout=3) as r: assert json.loads(r.read())["plant"]["model"] is True
    finally:
        svc.stop()
