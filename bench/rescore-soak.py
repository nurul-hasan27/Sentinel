#!/usr/bin/env python3
"""rescore-soak.py — what a saved soak record would score on the journal cap and file-handle rules added in P09 deviation 30. Read-only.
Plain English: replays the saved samples through the recorder's own summary; the soak's recorded verdict is not changed.
Usage: rescore-soak.py <soak.jsonl> <journal cap, e.g. 64M> [source of the cap]"""
import importlib.util, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("soak", ROOT / "blocks/observe/soak-record/block.py"); m = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(ROOT / "orchestrator")); spec.loader.exec_module(m)
f, cap_s = Path(sys.argv[1]), sys.argv[2]
src = sys.argv[3] if len(sys.argv) > 3 else "given on the command line"
ss = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
cap = m.parse_size(cap_s)
sm = m.summarise(ss, 5.0, 4.0, journal_cap_bytes=cap)
worst_units = sorted(((u, e.get("worst_in_boot_fd_rise", 0), e.get("fd_start_first"), e.get("fd_start_last")) for u, e in sm["units"].items()), key=lambda x: -(x[1] or 0))[:5]
print(f"record: {f} ({sm['samples']} samples, {sm['hours']} h, {sm['boots']} boots)")
print(f"journal: largest {sm['journal_bytes_max']} B against cap {cap} B ({cap_s}, {src}) -> {'UNDER the cap' if sm['journal_under_cap'] else 'OVER the cap' if sm['journal_under_cap'] is False else 'not judged'}")
print(f"file handles inside the judged boot(s): worst rise {sm['worst_in_boot_fd_rise']} (limit {sm['fd_slack']}) -> {'ok' if sm['worst_in_boot_fd_rise'] <= sm['fd_slack'] else 'OVER'}; growth judged in a boot: {sm['growth_judged']}")
print(f"file handles at boot start, first to last boot: worst rise {sm['worst_across_boots_fd_rise']} (limit {sm['fd_slack']}) -> {'ok' if sm['worst_across_boots_fd_rise'] <= sm['fd_slack'] else 'OVER'}")
print("largest in-boot handle rises:", ", ".join(f"{u} {r} (boot start {a} -> {b})" for u, r, a, b in worst_units))
print("The soak's recorded verdict (memory growth FAILED) is unchanged by this re-score.")
