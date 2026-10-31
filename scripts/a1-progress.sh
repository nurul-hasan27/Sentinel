#!/usr/bin/env bash
# a1-progress.sh — live progress of the P09 amendment-1 regression (s18). Plain English: shows what is running, what passed and failed, and a rough finish time.
# Usage: scripts/a1-progress.sh        (refreshes every 10 s; Ctrl-C to leave — it does not stop the run)
cd "$(dirname "$0")/.." || exit 1
LOG=evidence/P09-A1/run-log.txt
TOTAL=${TOTAL:-135}   # rough number of story runs in the whole chain (default 63 + stage A 24 + flagships 9 + 11 short + hardened ~14, minus overlap)
while true; do
  clear
  echo "P09 A1 regression on s18   now: $(date -u +%H:%M:%SZ)"
  echo "----------------------------------------------------------------"
  cur=$(pgrep -fl "sentinel run" | sed -E 's/.*sentinel run ([^ ]+).*/\1/' | head -1)
  grp=$(pgrep -fl "run-p09-a1-regression" | sed -E 's/.*regression.sh ([^ ]+) ([^ ]+).*/\2 on \1/' | head -1)
  [[ -n "$cur" ]] && echo "RUNNING NOW : $cur   (group: $grp)" || echo "RUNNING NOW : nothing (chain finished or waiting)"
  pass=$(grep -c '\] PASS ' "$LOG"); fail=$(grep -c '\] FAIL ' "$LOG"); flake=$(grep -c '\] FLAKE ' "$LOG")
  echo "PASSED: $pass   FAILED: $fail   start-up flakes retried: $flake"
  first=$(grep -m1 '\] PASS ' "$LOG" | cut -c1-20); [[ -n "$first" ]] && echo "first pass logged at $first"
  echo; echo "last 12 results:"; tail -12 "$LOG" | cut -c1-120
  echo; echo "(a FAIL in a 3-second burst = refused because the git tree was dirty, not a story result)"
  sleep 10
done
