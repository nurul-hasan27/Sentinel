#!/usr/bin/env bash
# run-fuzz.sh <seconds-per-target> — run the P06 fuzz targets one after the other and keep logs, counts and crash files.
# Plain English: lets the sanitizers watch two firmware-package parsers while random input is thrown at them. Run with the computer otherwise idle.
# Output: evidence/P06/fuzz/<target>.log and summary.txt (execs, coverage, crashes). Crash INPUTS and traces go to docs/private/fuzz-crashes (gitignored).
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; F="$ROOT/bench/.cache/p06/fuzz"; SECS="${1:-1800}"
OUT="$ROOT/evidence/P06/fuzz"; PRIV="$ROOT/docs/private/fuzz-crashes"; mkdir -p "$OUT" "$PRIV" "$F/crashes"
python3 "$ROOT/bench/fuzz/make-seeds.py" "$F/seeds" >/dev/null
: > "$OUT/summary.txt"
for t in fuzz-libpldm-package fuzz-pldm-package-parser; do
  C="$F/corpus-$t"; mkdir -p "$C"; rm -f "$F/crashes/"* 2>/dev/null
  ASAN_OPTIONS=detect_leaks=0:abort_on_error=0 "$F/$t" -max_total_time="$SECS" -artifact_prefix="$F/crashes/" -print_final_stats=1 "$C" "$F/seeds" > "$OUT/$t.log" 2>&1
  rc=$?; crashes=$(ls "$F/crashes" | wc -l | tr -d ' ')
  [[ "$crashes" != "0" ]] && cp "$F/crashes/"* "$PRIV/" 2>/dev/null
  execs=$(grep -E "stat::number_of_executed_units" "$OUT/$t.log" | awk '{print $2}'); cov=$(grep -E "^#[0-9]+.*cov:" "$OUT/$t.log" | tail -n 1 | grep -o "cov: [0-9]*")
  echo "$t seconds=$SECS exit=$rc execs=${execs:-?} ${cov:-cov: ?} crashes=$crashes corpus=$(ls "$C" | wc -l | tr -d ' ')" | tee -a "$OUT/summary.txt"
done
