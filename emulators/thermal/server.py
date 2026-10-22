"""server.py — the thermal plant and the pretend host as one small service (P07a, H1). Plain English: lets the BMC's Coordinator tell the rack "I am about to restart:
set the fans to the safe duty and watch me", and lets the bench read the temperature, the workload and the alarms. Plain HTTP/JSON on the bench network, like the cooling
unit simulator. The plant is stepped in real time every STEP seconds in a thread; `bmc_probe` says whether the BMC answers now.
Endpoints: GET /state; POST /fans {"duty": n} (the BMC's normal fan command); POST /prepare {"duty": 100, "watchdog_s": 30} (sets the safe duty and arms the host watchdog);
POST /disarm; POST /pumps {"ok": fraction}. A model; emulated, not real hardware."""
from __future__ import annotations
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .host import HostEmu
from .plant import ThermalPlant


class ThermalService:
    def __init__(self, plant: ThermalPlant | None = None, bmc_probe=lambda: True, step_s: float = 0.5, host: str = "0.0.0.0", port: int = 0, listener=None):
        self.plant = plant or ThermalPlant(listener=listener)
        if plant is not None and listener is not None: plant.listener = listener
        self.hostemu = HostEmu(self.plant, listener=listener)
        self.bmc_probe, self.step_s = bmc_probe, step_s
        self.stop_flag = threading.Event()
        s = self
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _send(self, code, obj):
                b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def _body(self):
                n = int(self.headers.get("Content-Length", "0") or 0)
                try: return json.loads(self.rfile.read(min(n, 65536))) if n else {}
                except ValueError: return None
            def do_GET(self):
                if self.path.split("?")[0] == "/state": self._send(200, s.state())
                else: self._send(404, {"error": "not found"})
            def do_POST(self):
                body = self._body()
                if body is None or not isinstance(body, dict): self._send(400, {"error": "bad JSON"}); return
                try:
                    if self.path == "/fans": s.plant.set_fan_duty(int(body["duty"])); self._send(200, s.state())
                    elif self.path == "/prepare":
                        s.plant.set_fan_duty(int(body.get("duty", 100))); s.hostemu.arm(float(body.get("watchdog_s", 30))); self._send(200, s.state())
                    elif self.path == "/disarm": s.hostemu.disarm(); self._send(200, s.state())
                    elif self.path == "/pumps": s.plant.pumps_ok = max(0.0, min(1.0, float(body["ok"]))); self._send(200, s.state())
                    else: self._send(404, {"error": "not found"})
                except (KeyError, ValueError, TypeError) as e:
                    self._send(400, {"error": str(e)})
        self.httpd = ThreadingHTTPServer((host, port), H); self.port = self.httpd.server_address[1]
        self.http_thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.sim_thread = threading.Thread(target=self._run, daemon=True)

    def state(self) -> dict:
        return {"plant": self.plant.snapshot(), "host": self.hostemu.snapshot(), "model_note": "thermal model of ours; not real hardware"}

    def _run(self):
        last = time.monotonic()
        while not self.stop_flag.is_set():
            time.sleep(self.step_s)
            now = time.monotonic(); dt = now - last; last = now
            try: answers = bool(self.bmc_probe())
            except Exception: answers = False
            self.plant.step(dt); self.hostemu.tick(dt, answers)

    def start(self): self.http_thread.start(); self.sim_thread.start(); return self
    def stop(self): self.stop_flag.set(); self.httpd.shutdown(); self.httpd.server_close()
