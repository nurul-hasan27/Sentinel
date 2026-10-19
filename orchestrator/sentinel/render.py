"""render.py — text rendering of trace events (terminal output, replay, asciinema recording).
Plain English: the same words appear live and in replay because both use this one function."""
import json, time
from pathlib import Path


def event_text(e: dict, eng: bool = False) -> str:
    mark = {"ok": "✓", "fail": "✗", "skipped": "–"}[e["status"]]
    out = f"[{e['t_ms']:>6} ms] {mark} {e['plane']:8} {e['title_plain']} — {e['result']}  (via {e['source']['probe']})\n"
    if e.get("plain"):
        out += f"             plain: {e['plain']}\n"
    if eng and e.get("detail_eng"):
        out += f"             eng:   {e['detail_eng']}\n"
    return out


def print_event(e: dict, eng: bool = False) -> None:
    print(event_text(e, eng), end="")


class CastWriter:
    """asciinema v3 recording (NDJSON): header line, then [interval_s, "o", text]."""
    def __init__(self, path: Path, eng: bool = True):
        self.f = path.open("w"); self.eng = eng; self.last = time.monotonic()
        self.f.write(json.dumps({"version": 3, "term": {"cols": 140, "rows": 40}, "timestamp": int(time.time()),
                                 "title": "Sentinel run (emulated BMC, not real hardware)"}) + "\n")
    def __call__(self, e: dict):
        now = time.monotonic()
        self.f.write(json.dumps([round(now - self.last, 3), "o", event_text(e, self.eng).replace("\n", "\r\n")]) + "\n")
        self.f.flush(); self.last = now
    def close(self): self.f.close()
