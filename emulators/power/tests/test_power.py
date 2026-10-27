"""Tests of the rack power model: a fake clock makes every number exact."""
import json, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from power.power import PowerRack, PowerServer, POWER


class Clock:
    def __init__(self): self.t = 100.0
    def __call__(self): return self.t
    def advance(self, s): self.t += s


def rack(**kw):
    c = Clock(); return c, PowerRack(clock=c, **kw)


def test_idle_draw_is_the_load_share_of_the_budget_and_energy_adds_up():
    c, r = rack(budget_w=1000, load_pct=60)
    c.advance(10); x = r.reading()
    assert x["power_w"] == 600 and x["budget_w"] == 1000 and x["cap_w"] is None and abs(x["energy_j"] - 6000) < 1


def test_a_surge_ramps_up_over_the_given_time():
    c, r = rack(); r.set_load(130, ramp_s=2)
    c.advance(1); assert abs(r.reading()["power_w"] - 950) < 20           # half way between 600 and 1300
    c.advance(1.5); assert r.reading()["power_w"] == 1300


def test_a_cap_pulls_the_draw_down_quickly_and_holds_it():
    c, r = rack(); r.set_load(130, 0); c.advance(1)
    assert r.set_cap(950) is True
    c.advance(1); assert r.reading()["power_w"] == 950
    c.advance(30); x = r.reading(); assert x["power_w"] == 950 and x["demand_w"] == 1300 and x["cap_w"] == 950


def test_the_draw_follows_the_slew_limit_not_a_jump():
    c, r = rack(); r.set_load(130, 0); c.advance(1); r.set_cap(950)
    c.advance(0.2); assert 1190 < r.reading()["power_w"] < 1300


def test_removing_the_cap_lets_the_load_back_up():
    c, r = rack(); r.set_load(130, 0); c.advance(1); r.set_cap(950); c.advance(3); r.set_cap(None); c.advance(0.5)
    assert r.reading()["power_w"] == 1300 and r.reading()["cap_w"] is None


def test_cap_fail_accepts_the_request_but_changes_nothing():
    c, r = rack(); r.set_cap_fail(True); r.set_load(130, 0); c.advance(1)
    assert r.set_cap(950) is False
    c.advance(5); x = r.reading(); assert x["cap_w"] is None and x["power_w"] == 1300
    assert any(e["kind"] == "cap-ignored" for e in r.log)


def test_a_cap_of_zero_or_less_is_refused():
    c, r = rack()
    for bad in (0, -5):
        try: r.set_cap(bad); assert False
        except ValueError: pass


def test_the_redfish_shape_and_the_http_control_work():
    srv = PowerServer(host="127.0.0.1").start()
    try:
        def call(method, path, body=None):
            req = urllib.request.Request(f"http://127.0.0.1:{srv.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None)
            try:
                with urllib.request.urlopen(req, timeout=5) as resp: return resp.status, json.loads(resp.read())
            except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
        s, t = call("GET", POWER); pc = t["PowerControl"][0]
        assert s == 200 and pc["PowerAllocatedWatts"] == 1000 and pc["PowerLimit"]["LimitInWatts"] is None and pc["Oem"]["Sentinel"]["simulator"] is True
        assert call("POST", "/sim/load/130/0")[0] == 200
        assert call("PATCH", POWER, {"PowerControl": [{"PowerLimit": {"LimitInWatts": 950}}]})[0] == 200
        assert call("GET", POWER)[1]["PowerControl"][0]["PowerLimit"]["LimitInWatts"] == 950
        assert call("PATCH", POWER, {"PowerControl": [{"PowerLimit": {"LimitInWatts": None}}]})[0] == 200
        assert call("PATCH", POWER, {"nope": 1})[0] == 400
        assert call("PATCH", POWER, {"PowerControl": [{"PowerLimit": {"LimitInWatts": -3}}]})[0] == 400
        assert call("POST", "/sim/bogus/1")[0] in (400, 404)
        assert call("GET", "/sim/series")[0] == 200
    finally:
        srv.stop()
