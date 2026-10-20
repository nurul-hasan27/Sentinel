"""lanemanager.py — dual-lane failover for error reports (S5), device side.
Plain English: send each error report on the active cable; if the BMC stops answering, retry, then switch to the
next cable and resend the same report, so no report is lost. Records exactly when the failure was noticed and
when traffic resumed, so the switch time can be measured. Duplicates (BMC got it but the answer was lost) are
possible by design and are counted, never hidden."""
from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Callable
from .device import Accelerator

Notify = Callable[[str, dict], None]


@dataclass
class SendResult:
    ok: bool
    lane: str
    attempts: int
    switched: bool = False
    switch_ms: int | None = None
    log: list = field(default_factory=list)


class LaneManager:
    def __init__(self, acc: Accelerator, order: list[str], *, retries: int = 2, ack_timeout_s: float = 1.0, notify: Notify | None = None):
        self.acc, self.order, self.retries, self.timeout = acc, list(order), retries, ack_timeout_s
        self.active = self.order[0]
        self.notify = notify or (lambda kind, info: None)
        self.failed: set[str] = set()
        self.sent = 0; self.acked = 0; self.lost = 0; self.attempts_total = 0; self.switches: list[dict] = []

    def _next_lane(self) -> str | None:
        for name in self.order:
            if name != self.active and name not in self.failed:
                return name
        return None

    async def send(self, cper: bytes) -> SendResult:
        self.sent += 1
        res = SendResult(False, self.active, 0)
        first_fail_t: float | None = None
        while True:
            for attempt in range(1, self.retries + 2):               # 1 try + `retries` retries on this lane
                res.attempts += 1; self.attempts_total += 1
                t_attempt = time.monotonic()
                r = await self.acc.send_cper(self.active, cper, timeout=self.timeout)
                res.log.append(r)
                if r["ok"]:
                    res.ok, res.lane = True, self.active
                    if first_fail_t is not None and res.switched:
                        res.switch_ms = int((time.monotonic() - first_fail_t) * 1000)
                        self.switches[-1]["resumed_ms"] = res.switch_ms
                        self.notify("resumed", {"lane": self.active, "switch_ms": res.switch_ms})
                    self.acked += 1
                    return res
                if first_fail_t is None:
                    first_fail_t = t_attempt                # switch time starts at the first send that got no answer
                self.notify("no_answer", {"lane": self.active, "attempt": attempt, "reason": r.get("reason", f"cc={r.get('completion_code')}")})
            # this lane is considered dead
            self.failed.add(self.active)
            nxt = self._next_lane()
            if nxt is None:
                self.lost += 1; res.lane = self.active
                self.notify("all_lanes_down", {"tried": sorted(self.failed)})
                self.failed.clear()                 # a lane may recover: the next report tries again from scratch
                return res
            self.switches.append({"from": self.active, "to": nxt, "at": time.time()})
            self.notify("switch", {"from": self.active, "to": nxt})
            self.active = nxt; res.switched = True

    def restore(self, lane: str):
        """A lane came back; it becomes eligible again (we keep using the current lane until it fails)."""
        self.failed.discard(lane); self.notify("lane_restored", {"lane": lane})
