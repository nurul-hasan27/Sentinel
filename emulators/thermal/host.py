"""host.py — the pretend server that the rack cools: it runs a workload, protects itself at 70 C, and watches the BMC (P07a, H1).
Plain English: three things. (1) A workload counter that keeps counting as long as the machine is healthy: this is the 'job that must not be lost'. (2) A thermal trip: at
the limit temperature the machine stops its work for good (the harm we are trying to avoid). (3) A watchdog on the host side: armed before a planned BMC restart, it
notices when the BMC stops answering for longer than a set time (30 s), raises an alarm, and forces the fans to the safe duty until the BMC is back and commands them
again. It watches the BMC with a probe function (in the bench: the BMC's web interface). Emulated, not real hardware; a real host-side agent needs a host-BMC channel
(Redfish host interface or similar) that is not modelled."""
from __future__ import annotations
import threading

from .plant import ThermalPlant


class HostEmu:
    def __init__(self, plant: ThermalPlant, listener=None):
        self.plant, self.listener = plant, listener
        self.work_done = 0.0               # seconds of useful work completed
        self.tripped_at: float | None = None
        self.armed = False; self.limit_s = 30.0; self.silent_for = 0.0; self.alarm_at: float | None = None
        self.alarms: list[dict] = []
        self.lock = threading.RLock()

    def _emit(self, kind: str, text: str, **kw):
        if self.listener:
            try: self.listener({"kind": kind, "text": text, "t": self.plant.t, "temp_c": round(self.plant.temp_c, 1), **kw})
            except Exception: pass

    def arm(self, limit_s: float = 30.0):
        with self.lock:
            self.armed, self.limit_s, self.silent_for, self.alarm_at = True, float(limit_s), 0.0, None
            self._emit("watchdog-armed", f"the host-side watchdog is armed: alarm after {self.limit_s:.0f} s of BMC silence")

    def disarm(self):
        with self.lock:
            self.armed = False; self._emit("watchdog-disarmed", "the host-side watchdog is switched off")

    def tick(self, dt: float, bmc_answers: bool):
        """One step of host time: work if healthy, trip at the limit, count BMC silence. `bmc_answers` is the probe result for this step."""
        with self.lock:
            if self.tripped_at is None:
                if self.plant.temp_c >= self.plant.LIMIT_C:
                    self.tripped_at = self.plant.t
                    self._emit("thermal-trip", f"the host stopped its work at {self.plant.temp_c:.0f} C; {self.work_done:.0f} s of work completed")
                else:
                    self.work_done += dt
            if bmc_answers:
                if self.alarm_at is not None: self._emit("bmc-answers-again", "the BMC answers again; the watchdog stands down once the BMC commands the fans")
                self.silent_for = 0.0; self.alarm_at = None
                self.plant.set_bmc_alive(True)
                return
            self.silent_for += dt
            self.plant.set_bmc_alive(False)
            if self.armed and self.alarm_at is None and self.silent_for >= self.limit_s:
                self.alarm_at = self.silent_for
                a = {"alarm": "bmc-silent", "after_s": round(self.silent_for, 1), "t": round(self.plant.t, 1), "temp_c": round(self.plant.temp_c, 1)}
                self.alarms.append(a); self.plant.host_override = True
                self._emit("alarm", f"ALARM: the BMC has been silent for {self.silent_for:.0f} s; the host forces the fans to the safe duty", **a)

    def snapshot(self) -> dict:
        with self.lock:
            return {"work_done_s": round(self.work_done, 1), "tripped": self.tripped_at is not None, "tripped_at": self.tripped_at, "armed": self.armed, "limit_s": self.limit_s,
                    "silent_for_s": round(self.silent_for, 1), "alarms": list(self.alarms)}
