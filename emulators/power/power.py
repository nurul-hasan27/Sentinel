"""power.py — pretend rack power: a workload that wants to draw some watts, a budget, a power cap, and an energy counter. Served as a Redfish Power resource.
Plain English: a fake electricity meter and a fake limiter for one rack. The workload asks for power (it can surge); if a cap is set the rack is held to it; the
meter adds up the energy. The BMC reads it and sets the cap; the bench sets how much the workload wants.
MODEL of ours with fixed numbers, not real hardware and not a measurement. Shape follows the public DMTF Redfish Power schema (PowerControl); behaviour is ours.
Docs: docs/adr/0043-surge-capping-policy.md, block README blocks/facility/power-model/README.md."""
from __future__ import annotations
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

BASE = "/redfish/v1"
POWER = f"{BASE}/Chassis/Rack/Power"
SIM_LABEL = {"simulator": True, "note": "Simulated rack power. A model, not real hardware."}
SLEW_DOWN_W_PER_S = 500.0      # how fast a cap pulls the rack's draw down (fixed model number)


class PowerRack:
    def __init__(self, budget_w: float = 1000.0, load_pct: float = 60.0, clock=time.monotonic, on_change=None):
        self.lock = threading.RLock()
        self.clock = clock
        self.budget_w = float(budget_w)
        self._from = self._to = budget_w * load_pct / 100.0
        self._ramp_t0 = clock(); self._ramp_s = 0.0
        self.cap_w: float | None = None
        self.cap_fail = False                     # True: a PATCH is accepted (HTTP 200) but the cap is not applied (the read-back catches it)
        self.power_w = self._to
        self.energy_j = 0.0
        self._last = clock()
        self.log: list[dict] = []
        self.series: list[tuple[float, float, float, float]] = []   # (seconds since start, power W, demand W, cap W or -1)
        self._t0 = clock(); self._last_sample = -1.0
        self.on_change = on_change or (lambda ev: None)

    def _note(self, kind: str, **kw):
        ev = {"seq": len(self.log) + 1, "t": time.time(), "kind": kind, **kw}
        self.log.append(ev); self.on_change(ev)

    def demand_w(self, now: float | None = None) -> float:
        now = self.clock() if now is None else now
        if self._ramp_s <= 0 or now - self._ramp_t0 >= self._ramp_s: return self._to
        f = (now - self._ramp_t0) / self._ramp_s
        return self._from + (self._to - self._from) * f

    def _advance(self):
        now = self.clock()
        while self._last < now:
            step = min(0.1, now - self._last)
            self._last += step
            want = self.demand_w(self._last)
            target = want if self.cap_w is None else min(want, self.cap_w)
            if target >= self.power_w: self.power_w = target
            else: self.power_w = max(target, self.power_w - SLEW_DOWN_W_PER_S * step)
            self.energy_j += self.power_w * step
            t = self._last - self._t0
            if t - self._last_sample >= 0.25:
                self._last_sample = t
                self.series.append((round(t, 2), round(self.power_w, 1), round(want, 1), -1.0 if self.cap_w is None else round(self.cap_w, 1)))

    # --- control from the bench ------------------------------------------------------------------------
    def set_load(self, load_pct: float, ramp_s: float = 0.0):
        with self.lock:
            self._advance()
            self._from, self._to = self.demand_w(), self.budget_w * load_pct / 100.0
            self._ramp_t0, self._ramp_s = self.clock(), float(ramp_s)
            self._note("load", load_pct=load_pct, ramp_s=ramp_s, budget_w=self.budget_w)

    def set_cap_fail(self, on: bool):
        with self.lock: self.cap_fail = bool(on); self._note("cap-fail", on=bool(on))

    # --- control from the BMC (Redfish PATCH) -----------------------------------------------------------
    def set_cap(self, watts: float | None, who: str = "redfish-client") -> bool:
        with self.lock:
            self._advance()
            if watts is not None and watts <= 0: raise ValueError("LimitInWatts must be greater than 0 or null")
            if self.cap_fail:
                self._note("cap-ignored", asked_w=watts, who=who); return False
            self.cap_w = None if watts is None else float(watts); self._note("cap", cap_w=self.cap_w, who=who); return True

    # --- readings ---------------------------------------------------------------------------------------
    def reading(self) -> dict:
        with self.lock:
            self._advance()
            return {"power_w": round(self.power_w, 1), "demand_w": round(self.demand_w(), 1), "budget_w": self.budget_w, "cap_w": self.cap_w, "energy_j": round(self.energy_j, 1)}

    def tree(self) -> dict:
        r = self.reading()
        return {"@odata.id": POWER, "@odata.type": "#Power.v1_7_1.Power", "Id": "Power", "Name": "Rack power (model)", "Oem": {"Sentinel": SIM_LABEL},
                "PowerControl": [{"@odata.id": f"{POWER}#/PowerControl/0", "MemberId": "0", "Name": "Rack power control", "PowerConsumedWatts": r["power_w"], "PowerAllocatedWatts": r["budget_w"],
                                  "PowerLimit": {"LimitInWatts": r["cap_w"], "LimitException": "LogEventOnly"},
                                  "Oem": {"Sentinel": {"DemandWatts": r["demand_w"], "EnergyJoules": r["energy_j"], **SIM_LABEL}}}]}


def make_handler(rack: PowerRack):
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
            p = self._path()
            if p == POWER: return self._send(200, rack.tree())
            if p == "/sim/series":
                with rack.lock: rack._advance(); s = list(rack.series)
                try: since = float(parse_qs(urlparse(self.path).query).get("since", ["-1"])[0])
                except ValueError: return self._send(400, {"error": {"message": "since must be a number"}})
                return self._send(200, {"series": [x for x in s if x[0] > since], "label": SIM_LABEL})
            if p == "/sim/events":
                with rack.lock: return self._send(200, {"events": list(rack.log), "label": SIM_LABEL})
            self._send(404, {"error": {"code": "Base.1.0.ResourceNotFound", "message": f"{p} not found"}})
        def do_PATCH(self):
            p, b = self._path(), self._body()
            if p != POWER: return self._send(404, {"error": {"message": f"{p} not found"}})
            try:
                lim = b["PowerControl"][0]["PowerLimit"]["LimitInWatts"]
                if lim is not None and (isinstance(lim, bool) or not isinstance(lim, (int, float))): raise TypeError
            except (KeyError, IndexError, TypeError):
                return self._send(400, {"error": {"code": "Base.1.0.PropertyMissing", "message": "PowerControl[0].PowerLimit.LimitInWatts (number or null) is required"}})
            try: rack.set_cap(lim, who=self.headers.get("X-Sentinel-Who", "redfish-client"))
            except ValueError as e: return self._send(400, {"error": {"code": "Base.1.0.PropertyValueOutOfRange", "message": str(e)}})
            self._send(200, rack.tree())
        def do_POST(self):
            p = self._path()
            if p.startswith("/sim/"):
                try:
                    parts = p.split("/")[2:]
                    if parts[0] == "load": rack.set_load(float(parts[1]), float(parts[2]) if len(parts) > 2 else 0.0)
                    elif parts[0] == "cap_fail": rack.set_cap_fail(parts[1] == "on")
                    else: return self._send(404, {"error": {"message": "unknown sim control"}})
                except (IndexError, ValueError) as e: return self._send(400, {"error": {"message": f"bad sim control: {e}"}})
                return self._send(200, {"ok": True})
            self._send(404, {"error": {"message": f"{p} not found"}})
    return H


class PowerServer:
    """Runs the model on a port (0 = pick one): s = PowerServer(); s.start(); ... s.stop()."""
    def __init__(self, rack: PowerRack | None = None, host: str = "0.0.0.0", port: int = 0):
        self.rack = rack or PowerRack(); self.httpd = ThreadingHTTPServer((host, port), make_handler(self.rack)); self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]; self._t: threading.Thread | None = None
    def start(self): self._t = threading.Thread(target=self.httpd.serve_forever, daemon=True); self._t.start(); return self
    def stop(self): self.httpd.shutdown(); self.httpd.server_close()


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Simulated rack power (model). Not real hardware."); ap.add_argument("--port", type=int, default=8072)
    a = ap.parse_args(); s = PowerServer(port=a.port); print(f"power model on :{s.port} (model, not real hardware)"); s.httpd.serve_forever()
