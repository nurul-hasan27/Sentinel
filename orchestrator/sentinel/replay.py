"""replay.py — read a saved run back as the same event stream a live run produces.
Plain English: replays never re-fake anything; they read trace.jsonl from the bundle."""
import json
from pathlib import Path
from typing import Iterator


def trace_path(run: str | Path) -> Path:
    p = Path(run)
    return p / "trace.jsonl" if p.is_dir() else p


def load_events(run: str | Path) -> Iterator[dict]:
    for line in trace_path(run).read_text().splitlines():
        if line.strip():
            yield json.loads(line)
