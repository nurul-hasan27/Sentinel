"""plant.py — a MODEL of how hot the cooled rack gets, used to test what the BMC does while it is restarting (P07a, H1).
Plain English: a small equation, not physics from a real machine. The rack makes heat; fans and pumps carry it away. With the fans stopped it warms 0.5 degrees every
second; with the fans at full duty it settles at 55 degrees; at 70 degrees the host protects itself and stops its work. What the fans do while the BMC is restarting
is NOT known for the real board (public evidence: it depends on the board, see docs/research/hitless/01a-source-log-bmc.md S31-S35), so it is a setting
of this model: 'stop' (fans go to 0, the worst case seen in public evidence), 'hold' (the last duty is kept) or 'full' (fans go to 100).
FIXED NUMBERS (docs/phases/P07a-closure-and-bmc-update/PLAN.md section 4): start 40 C, heat 0.5 C per second, ambient 25 C, safe settle 55 C, limit 70 C.
Equation: dT/dt = HEAT - C_MAX * (duty/100) * pump_factor * (T - AMBIENT), C_MAX = HEAT / (SAFE - AMBIENT), so duty 0 gives a straight 0.5 C/s and duty 100 settles at 55 C.
A model of ours; emulated, not real hardware, and it says nothing about real fans during a real reset."""
from __future__ import annotations
import threading, time


class ThermalPlant:
    START_C, AMBIENT_C, HEAT_C_PER_S, SAFE_C, LIMIT_C = 40.0, 25.0, 0.5, 55.0, 70.0
    C_MAX = HEAT_C_PER_S / (SAFE_C - AMBIENT_C)

    def __init__(self, on_bmc_loss: str = "stop", listener=None):
        if on_bmc_loss not in ("stop", "hold", "full"):
            raise ValueError("on_bmc_loss must be stop, hold or full")
        self.on_bmc_loss, self.listener = on_bmc_loss, listener
        self.temp_c = self.START_C
        self.fan_duty = 60          # what the BMC last commanded (a normal running value)
        self.pumps_ok = 1.0         # fraction of pumps running (set from the cooling unit)
        self.bmc_alive = True
        self.host_override = False  # the host-side watchdog forces full duty while the BMC is silent
        self.t = 0.0
        self.max_temp_c = self.START_C
        self.limit_reached_at: float | None = None
        self.history: list[tuple[float, float, float]] = []   # (model time, temperature, effective duty)
        self.lock = threading.RLock()

    def _emit(self, kind: str, text: str, **kw):
        if self.listener:
            try: self.listener({"kind": kind, "text": text, "t": self.t, "temp_c": round(self.temp_c, 1), **kw})
            except Exception: pass

    def effective_duty(self) -> float:
        """The fan duty that really cools: the BMC's command while it lives; the board's behaviour while it does not; full if the host watchdog says so."""
        if self.host_override: return 100.0
        if self.bmc_alive: return float(self.fan_duty)
        return {"stop": 0.0, "hold": float(self.fan_duty), "full": 100.0}[self.on_bmc_loss]

    def set_fan_duty(self, duty: int):
        if not 0 <= duty <= 100: raise ValueError("duty must be 0..100")
        with self.lock:
            self.fan_duty = int(duty)
            if self.bmc_alive and self.host_override: self.host_override = False; self._emit("handback", "the BMC commands the fans again; the host watchdog lets go")

    def set_bmc_alive(self, alive: bool):
        with self.lock:
            if alive == self.bmc_alive: return
            self.bmc_alive = alive
            self._emit("bmc-lost" if not alive else "bmc-back", f"the BMC {'stopped answering' if not alive else 'is back'}; the fans now run at {self.effective_duty():.0f} %")

    def step(self, dt: float):
        with self.lock:
            duty = self.effective_duty()
            factor = 0.5 + 0.5 * self.pumps_ok
            self.temp_c += (self.HEAT_C_PER_S - self.C_MAX * (duty / 100.0) * factor * (self.temp_c - self.AMBIENT_C)) * dt
            self.t += dt
            self.max_temp_c = max(self.max_temp_c, self.temp_c)
            if self.temp_c >= self.LIMIT_C and self.limit_reached_at is None:
                self.limit_reached_at = self.t
                self._emit("limit", f"the rack reached {self.LIMIT_C:.0f} C: the host protects itself")
            self.history.append((round(self.t, 2), round(self.temp_c, 2), duty))

    def snapshot(self) -> dict:
        with self.lock:
            return {"temp_c": round(self.temp_c, 2), "max_temp_c": round(self.max_temp_c, 2), "fan_duty_commanded": self.fan_duty, "fan_duty_effective": self.effective_duty(),
                    "pumps_ok": self.pumps_ok, "bmc_alive": self.bmc_alive, "host_override": self.host_override, "limit_c": self.LIMIT_C,
                    "limit_reached_at": self.limit_reached_at, "model_time_s": round(self.t, 1), "on_bmc_loss": self.on_bmc_loss, "model": True}
