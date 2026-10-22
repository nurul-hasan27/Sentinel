"""cdu.py — pretend cooling distribution unit (CDU) with pumps, a valve and leak detectors, served as Redfish.
Plain English: a fake water-cooling cabinet. The BMC (or you with curl) can read it, close its valve and see a pump fail.
SIMULATOR, not real hardware. Tree shape follows the DMTF public-cooling-unit mockup (BSD-3, DSP2064); state and behaviour are ours.
Docs: docs/adr/0022-cdu-simulator-scope.md · block README blocks/facility/cdu/README.md"""
from __future__ import annotations
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE = "/redfish/v1"
CDU = f"{BASE}/ThermalEquipment/CDUs/1"
CHASSIS = f"{BASE}/Chassis/CDU"
FULL_FLOW_LPM = 42.0
SIM_LABEL = {"simulator": True, "note": "Simulated cooling unit. Not real hardware."}


class Cdu:
    """The state machine. All changes go through methods so the request log and the callbacks see them."""

    def __init__(self, pumps: int = 2, on_change=None):
        self.lock = threading.RLock()
        self.pumps = {str(i + 1): "OK" for i in range(pumps)}           # OK | Critical (failed)
        self.valve_setpoint = 100                                       # percent open; 0 = closed
        self.leaks = {"Moisture": "OK", "Overflow": "OK"}               # OK | Warning | Critical
        self.log: list[dict] = []
        self.on_change = on_change or (lambda ev: None)

    # --- behaviour -------------------------------------------------------
    def _note(self, kind: str, **kw):
        ev = {"seq": len(self.log) + 1, "t": time.time(), "kind": kind, **kw}   # seq: 1, 2, 3 ... so a reader can say "everything after N"
        self.log.append(ev); self.on_change(ev)

    def fail_pump(self, n: str):
        with self.lock:
            if n not in self.pumps: raise KeyError(n)
            self.pumps[n] = "Critical"; self._note("pump", pump=n, state="failed")

    def restore_pump(self, n: str):
        with self.lock:
            if n not in self.pumps: raise KeyError(n)
            self.pumps[n] = "OK"; self._note("pump", pump=n, state="restored")

    def set_valve(self, percent: int, who: str = "operator"):
        if not 0 <= percent <= 100: raise ValueError("SetPoint must be 0..100")
        with self.lock:
            self.valve_setpoint = percent; self._note("valve", setpoint=percent, who=who)

    def set_leak(self, detector: str, state: str):
        if detector not in self.leaks or state not in ("OK", "Warning", "Critical"): raise ValueError((detector, state))
        with self.lock:
            self.leaks[detector] = state; self._note("leak", detector=detector, state=state)

    # --- derived readings ------------------------------------------------
    def running_pumps(self) -> int: return sum(1 for s in self.pumps.values() if s == "OK")
    def flow_lpm(self) -> float:
        return round(FULL_FLOW_LPM * (self.running_pumps() / len(self.pumps)) * (self.valve_setpoint / 100), 1)
    def pump_health(self) -> str:
        r = self.running_pumps()
        return "OK" if r == len(self.pumps) else ("Warning" if r else "Critical")
    def leak_health(self) -> str:
        v = set(self.leaks.values()); return "Critical" if "Critical" in v else ("Warning" if "Warning" in v else "OK")
    def health(self) -> str:
        order = ["OK", "Warning", "Critical"]; return max(self.pump_health(), self.leak_health(), key=order.index)

    # --- the Redfish tree -------------------------------------------------
    def tree(self) -> dict[str, dict]:
        with self.lock:
            def res(uri, otype, **kw): return uri, {"@odata.id": uri, "@odata.type": otype, "Oem": {"Sentinel": SIM_LABEL}, **kw}
            t = dict([
                res(BASE, "#ServiceRoot.v1_17_0.ServiceRoot", Id="RootService", Name="Sentinel CDU simulator", RedfishVersion="1.22.0",
                    ThermalEquipment={"@odata.id": f"{BASE}/ThermalEquipment"}, Chassis={"@odata.id": f"{BASE}/Chassis"}),
                res(f"{BASE}/ThermalEquipment", "#ThermalEquipment.v1_0_0.ThermalEquipment", Id="ThermalEquipment", CDUs={"@odata.id": f"{BASE}/ThermalEquipment/CDUs"}),
                res(f"{BASE}/ThermalEquipment/CDUs", "#CoolingUnitCollection.CoolingUnitCollection", Name="CDUs", Members=[{"@odata.id": CDU}], **{"Members@odata.count": 1}),
                res(CDU, "#CoolingUnit.v1_6_0.CoolingUnit", Id="1", EquipmentType="CDU", Name="Simulated rack CDU",
                    Status={"State": "Enabled", "Health": self.health()},
                    Pumps={"@odata.id": f"{CDU}/Pumps"}, LeakDetection={"@odata.id": f"{CDU}/LeakDetection"}),
                res(f"{CDU}/Pumps", "#PumpCollection.PumpCollection", Name="Pumps",
                    Members=[{"@odata.id": f"{CDU}/Pumps/{n}"} for n in self.pumps], **{"Members@odata.count": len(self.pumps)}),
                res(f"{CDU}/LeakDetection", "#LeakDetection.v1_2_0.LeakDetection", Id="LeakDetection", Name="Leak Detection Systems",
                    Status={"State": "Enabled", "Health": self.leak_health()},
                    LeakDetectorGroups=[{"GroupName": "Detectors in the CDU", "Status": {"Health": self.leak_health()},
                                         "Detectors": [{"DataSourceUri": f"{CHASSIS}/LeakDetectors/{d}", "DeviceName": d, "DetectorState": s} for d, s in self.leaks.items()]}]),
                res(f"{CHASSIS}/Controls/PrimaryValve", "#Control.v1_8_1.Control", Id="PrimaryValve", Name="Primary coolant valve",
                    PhysicalContext="CoolantConnector", ControlType="Percent", ControlMode="Manual", SetPoint=self.valve_setpoint, SetPointUnits="Percent",
                    Status={"State": "Enabled", "Health": "OK"}),
                res(f"{CHASSIS}/Sensors/PrimaryFlow", "#Sensor.v1_14_0.Sensor", Id="PrimaryFlow", Name="Primary Flow", ReadingType="LiquidFlowLPM",
                    Reading=self.flow_lpm(), ReadingUnits="L/min", Status={"State": "Enabled", "Health": "OK"}),
            ])
            for n, s in self.pumps.items():
                speed = 0.0 if s != "OK" else 38.5
                u, d = res(f"{CDU}/Pumps/{n}", "#Pump.v1_2_0.Pump", Id=n, Name=f"CDU Pump {n}", PumpType="Liquid",
                           Status={"State": "Enabled" if s == "OK" else "UnavailableOffline", "Health": s}, PumpSpeedPercent={"Reading": speed},
                           Actions={"#Pump.SetMode": {"target": f"{CDU}/Pumps/{n}/Actions/Pump.SetMode"}})
                t[u] = d
            for det, s in self.leaks.items():
                u, d = res(f"{CHASSIS}/LeakDetectors/{det}", "#LeakDetector.v1_6_1.LeakDetector", Id=det, Name=f"{det} Leak Detector", LeakDetectorType=det,
                           DetectorState=s, Status={"State": "Enabled", "Health": s})
                t[u] = d
            return t


def make_handler(cdu: Cdu):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, *a): pass
        def _send(self, code: int, body: dict | None):
            raw = json.dumps(body or {}).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw)))
            self.send_header("OData-Version", "4.0"); self.end_headers(); self.wfile.write(raw)
        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            try: return json.loads(self.rfile.read(n) or b"{}")
            except json.JSONDecodeError: return {"__bad__": True}
        def _path(self) -> str: return self.path.split("?")[0].rstrip("/") or "/"
        def do_GET(self):
            p = self._path(); t = cdu.tree()
            if p == "/sim/events":                           # simulator control (NOT Redfish): the persistent event log, for catch-up after a BMC restart
                try: since = int(parse_qs(urlparse(self.path).query).get("since", ["0"])[0])
                except ValueError: return self._send(400, {"error": {"message": "since must be an integer"}})
                with cdu.lock: evs = [e for e in cdu.log if e["seq"] > since]; last = len(cdu.log)
                return self._send(200, {"events": evs, "last_seq": last, "label": SIM_LABEL})
            if p == "/redfish": return self._send(200, {"v1": BASE})
            if p in t: return self._send(200, t[p])
            self._send(404, {"error": {"code": "Base.1.0.ResourceNotFound", "message": f"{p} not found"}})
        def do_PATCH(self):
            p, b = self._path(), self._body()
            if p != f"{CHASSIS}/Controls/PrimaryValve": return self._send(404, {"error": {"message": f"{p} not found"}})
            if "SetPoint" not in b or isinstance(b["SetPoint"], bool) or not isinstance(b["SetPoint"], (int, float)):
                return self._send(400, {"error": {"code": "Base.1.0.PropertyMissing", "message": "SetPoint (number 0..100) is required"}})
            try: cdu.set_valve(int(b["SetPoint"]), who=self.headers.get("X-Sentinel-Who", "redfish-client"))
            except ValueError as e: return self._send(400, {"error": {"code": "Base.1.0.PropertyValueOutOfRange", "message": str(e)}})
            self._send(200, cdu.tree()[p])
        def do_POST(self):
            p, b = self._path(), self._body()
            if p.startswith("/sim/"):                        # simulator control (NOT Redfish): lets the bench inject faults from outside
                try:
                    _, _, kind, what, arg = (p.split("/") + ["", ""])[:5]
                    if kind == "pump": (cdu.fail_pump if arg == "fail" else cdu.restore_pump)(what)
                    elif kind == "leak": cdu.set_leak(what, arg)
                    else: return self._send(404, {"error": {"message": "unknown sim control"}})
                except (KeyError, ValueError) as e: return self._send(400, {"error": {"message": f"bad sim control: {e}"}})
                return self._send(200, {"ok": True})
            self._send(404, {"error": {"message": f"{p} not found"}})
    return H


class CduServer:
    """Runs the simulator on a port (0 = pick one). Use as: s = CduServer(); s.start(); ... s.stop()."""
    def __init__(self, cdu: Cdu | None = None, host: str = "0.0.0.0", port: int = 0):
        self.cdu = cdu or Cdu(); self.httpd = ThreadingHTTPServer((host, port), make_handler(self.cdu)); self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]; self._t: threading.Thread | None = None
    def start(self): self._t = threading.Thread(target=self.httpd.serve_forever, daemon=True); self._t.start(); return self
    def stop(self): self.httpd.shutdown(); self.httpd.server_close()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Simulated cooling unit (Redfish). Not real hardware."); ap.add_argument("--port", type=int, default=8070)
    a = ap.parse_args(); s = CduServer(port=a.port); print(f"CDU simulator on :{s.port} (simulator, not real hardware)"); s.httpd.serve_forever()
