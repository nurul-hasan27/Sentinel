"""render.py — one-line text rendering of a trace event (used by `run` and `replay`).
Plain English: the same words appear live and in replay because both use this."""
def print_event(e: dict, eng: bool = False) -> None:
    mark = {"ok": "✓", "fail": "✗", "skipped": "–"}[e["status"]]
    print(f"[{e['t_ms']:>6} ms] {mark} {e['plane']:8} {e['title_plain']} — {e['result']}  (via {e['source']['probe']})")
    if e.get("plain"):
        print(f"             plain: {e['plain']}")
    if eng and e.get("detail_eng"):
        print(f"             eng:   {e['detail_eng']}")
