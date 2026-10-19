"""events.py — the Emitter: the one place trace events are created and written.
Plain English: stamps every hop with a sequence number and time, refuses events that
break the schema (so nothing unlabelled reaches the screen), writes trace.jsonl and
hands each event to live viewers (terminal UI, web console)."""
from __future__ import annotations
import asyncio, json, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from .trace import validate_event


class EmitError(ValueError):
    pass


class Emitter:
    def __init__(self, run_dir: Path, scenario_id: str, run_id: str, live: bool = True):
        self.run_dir, self.scenario_id, self.run_id, self.live = run_dir, scenario_id, run_id, live
        self.seq = 0
        self.t0 = time.monotonic()
        self.listeners: list[Callable[[dict], None]] = []
        self.queues: list[asyncio.Queue] = []
        run_dir.mkdir(parents=True, exist_ok=True)
        self._f = (run_dir / "trace.jsonl").open("w")
        self.events: list[dict] = []

    def emit(self, **fields) -> dict:
        ev = {
            "schema": "sentinel.trace/v1", "scenario_id": self.scenario_id, "run_id": self.run_id,
            "seq": self.seq, "t_ms": int((time.monotonic() - self.t0) * 1000),
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            **fields,
        }
        if self.live and ev.get("sample"):
            raise EmitError("sample events are not allowed in a live run")
        problems = validate_event(ev)
        if problems:
            raise EmitError("refusing invalid trace event: " + "; ".join(problems))
        self.seq += 1
        self._f.write(json.dumps(ev, separators=(",", ":")) + "\n"); self._f.flush()
        self.events.append(ev)
        for cb in self.listeners: cb(ev)
        for q in self.queues: q.put_nowait(ev)
        return ev

    def close(self):
        self._f.close()
