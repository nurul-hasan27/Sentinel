"""Tests for the CDU simulator: state machine and its Redfish face. Plain English: pump failure and valve closing change what a client sees."""
import json, sys, urllib.request, urllib.error
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cdu.cdu import Cdu, CduServer, CDU, CHASSIS, BASE


def call(srv, method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())


@pytest.fixture
def srv():
    s = CduServer(host="127.0.0.1").start(); yield s; s.stop()


def test_tree_is_labelled_simulator_and_starts_healthy(srv):
    code, root = call(srv, "GET", BASE); assert code == 200 and root["Oem"]["Sentinel"]["simulator"] is True
    code, cdu = call(srv, "GET", CDU); assert cdu["Status"]["Health"] == "OK" and cdu["EquipmentType"] == "CDU"


def test_pump_failure_changes_the_tree(srv):
    assert call(srv, "GET", f"{CHASSIS}/Sensors/PrimaryFlow")[1]["Reading"] == 42.0
    assert call(srv, "POST", "/sim/pump/2/fail")[0] == 200
    pump = call(srv, "GET", f"{CDU}/Pumps/2")[1]
    assert pump["Status"]["Health"] == "Critical" and pump["PumpSpeedPercent"]["Reading"] == 0.0
    assert call(srv, "GET", CDU)[1]["Status"]["Health"] == "Warning"          # one of two pumps still runs
    assert call(srv, "GET", f"{CHASSIS}/Sensors/PrimaryFlow")[1]["Reading"] == 21.0
    call(srv, "POST", "/sim/pump/2/restore")
    assert call(srv, "GET", CDU)[1]["Status"]["Health"] == "OK"


def test_closing_the_valve_stops_the_flow_and_is_logged(srv):
    code, v = call(srv, "PATCH", f"{CHASSIS}/Controls/PrimaryValve", {"SetPoint": 0}); assert code == 200 and v["SetPoint"] == 0
    assert call(srv, "GET", f"{CHASSIS}/Sensors/PrimaryFlow")[1]["Reading"] == 0.0
    assert [e for e in srv.cdu.log if e["kind"] == "valve"][-1]["setpoint"] == 0


@pytest.mark.parametrize("body", [{}, {"SetPoint": "closed"}, {"SetPoint": True}, {"SetPoint": 101}, {"SetPoint": -1}])
def test_bad_valve_requests_are_refused_and_change_nothing(srv, body):
    code, _ = call(srv, "PATCH", f"{CHASSIS}/Controls/PrimaryValve", body); assert code == 400
    assert srv.cdu.valve_setpoint == 100


def test_leak_state_shows_in_leak_detection(srv):
    call(srv, "POST", "/sim/leak/Overflow/Critical")
    ld = call(srv, "GET", f"{CDU}/LeakDetection")[1]
    assert ld["Status"]["Health"] == "Critical"
    assert {d["DeviceName"]: d["DetectorState"] for d in ld["LeakDetectorGroups"][0]["Detectors"]}["Overflow"] == "Critical"


def test_unknown_things_are_404_or_400(srv):
    assert call(srv, "GET", f"{CDU}/Pumps/9")[0] == 404
    assert call(srv, "POST", "/sim/pump/9/fail")[0] == 400
    assert call(srv, "POST", "/sim/leak/Moisture/Wet")[0] == 400
    assert call(srv, "PATCH", f"{CHASSIS}/Controls/Nope", {"SetPoint": 1})[0] == 404


def test_all_pumps_failed_is_critical_and_callbacks_fire():
    seen = []; c = Cdu(on_change=seen.append)
    c.fail_pump("1"); c.fail_pump("2")
    assert c.health() == "Critical" and c.flow_lpm() == 0.0 and [e["state"] for e in seen] == ["failed", "failed"]


def test_event_log_has_sequence_numbers_and_can_be_read_from_a_cursor(srv):
    code, body = call(srv, "GET", "/sim/events?since=0")
    assert code == 200 and body["events"] == [] and body["last_seq"] == 0
    call(srv, "POST", "/sim/leak/Moisture/Critical"); call(srv, "POST", "/sim/pump/1/fail")
    code, body = call(srv, "GET", "/sim/events?since=0")
    assert [e["seq"] for e in body["events"]] == [1, 2] and body["last_seq"] == 2
    assert body["events"][0]["kind"] == "leak" and body["events"][1]["kind"] == "pump"
    code, body = call(srv, "GET", "/sim/events?since=1")
    assert [e["seq"] for e in body["events"]] == [2]
    code, body = call(srv, "GET", f"/sim/events?since={1 << 60}")
    assert body["events"] == [] and body["last_seq"] == 2, "a huge cursor reads the end of the log without replaying it"
    assert call(srv, "GET", "/sim/events?since=abc")[0] == 400
