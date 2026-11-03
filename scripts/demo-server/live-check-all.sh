#!/usr/bin/env bash
# live-check-all.sh — run a list of stories live on the cloud bench, one after the other, and keep one result line per story (P10).
# Plain English: finds out which stories really run on the cloud machine (its QEMU is the distribution's, not the project's own build), so the
# website only offers "Run live" for those. Needs an SSH tunnel or HTTPS address, a login, and BENCH_PASSWORD in the environment.
# Usage: BENCH_PASSWORD=... live-check-all.sh <base-url> <user> story1.yaml story2.yaml ...   Output: evidence/P10/live/results.jsonl
set -uo pipefail
cd "$(dirname "$0")/../.."
BASE="$1"; USER_="$2"; shift 2
mkdir -p evidence/P10/live
for s in "$@"; do
  out=$(.venv/bin/python scripts/demo-server/live-smoke.py "$BASE" "$USER_" "$s" --timeout 1800 2>&1)
  line=$(printf '%s\n' "$out" | grep '^RESULT ' | sed 's/^RESULT //')
  [ -n "$line" ] || line="{\"story\": \"$s\", \"ok\": false, \"error\": \"$(printf '%s' "$out" | tail -1 | tr '"' "'" | cut -c1-200)\"}"
  echo "$line" | tee -a evidence/P10/live/results.jsonl
done
