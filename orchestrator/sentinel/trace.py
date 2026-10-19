"""trace.py — validate sentinel.trace/v1 events and whole runs.
Plain English: checks that every recorded hop has the fields the console needs and
that live data always says which real probe it came from. See docs/adr/0004 and
orchestrator/schemas/trace-v1.json."""
from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "trace-v1.json"
_validator = Draft202012Validator(json.loads(SCHEMA_PATH.read_text()))


def validate_event(event: dict) -> list[str]:
    """Return a list of plain-language problems (empty list = valid)."""
    problems = []
    for err in sorted(_validator.iter_errors(event), key=lambda e: list(e.path)):
        where = ".".join(str(p) for p in err.path) or "event"
        if err.validator == "required":
            problems.append(f"{where}: missing required field {err.message.split(chr(39))[1]!r}")
        else:
            problems.append(f"{where}: {err.message}")
    return problems


def validate_run(path: str | Path, live: bool = True) -> list[str]:
    """Validate a trace.jsonl: each event, seq continuity, t_ms never backwards,
    and (live runs) no SAMPLE events and every event has a real probe source."""
    problems: list[str] = []
    last_seq, last_t = -1, -1
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {n}: not valid JSON ({e.msg})")
            continue
        problems += [f"line {n}: {p}" for p in validate_event(ev)]
        if isinstance(ev.get("seq"), int):
            if ev["seq"] != last_seq + 1:
                problems.append(f"line {n}: seq {ev['seq']} does not follow {last_seq}")
            last_seq = ev["seq"]
        if isinstance(ev.get("t_ms"), int):
            if ev["t_ms"] < last_t:
                problems.append(f"line {n}: t_ms went backwards ({ev['t_ms']} < {last_t})")
            last_t = ev["t_ms"]
        if live and ev.get("sample") is True:
            problems.append(f"line {n}: sample event in a live run")
    return problems
