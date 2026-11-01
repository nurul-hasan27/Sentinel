#!/usr/bin/env bash
# run-lane-stall-series.sh <image-name> [runs] [retries] — run the three-lane story several times and count how often the I2C lane stalls (P09, A3).
# Plain English: the BMC sometimes stops half way through setting up the I2C lane. With the bench's retries switched off (default 0) each stall fails the run, and the
# bench writes the BMC's interface counters and kernel messages (ssh.jsonl: stall-diag) so the runs can be compared. Prints one line per run and the stall rate.
# Usage: bench/run-lane-stall-series.sh evb-ast2600-p09-s16 10 0 [story]      (needs a clean tree for evidence, an idle Mac for fair timing)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
IMG="${1:?image name}"; N="${2:-10}"; RETRIES="${3:-0}"; STORY="${4:-three-lane-failover}"   # 4th argument: another story (e.g. lane-i2c: the I2C lane alone)
export SENTINEL_IMAGE_DEFAULT="$IMG" SENTINEL_LANE_RETRIES="$RETRIES"
ln -sf "$IMG.static.mtd" bench/.cache/current.mtd
stalls=0; fails=0
for i in $(seq 1 "$N"); do
  bench/qemu-local.sh down >/dev/null 2>&1; sleep 3
  MARK=$(mktemp); sleep 1
  sets=""; grep -q '^  image:' stories/$STORY.yaml && sets="--set image=$IMG"      # this story boots current.mtd (linked above) unless it has an image variable
  .venv/bin/sentinel run stories/$STORY.yaml $sets > /tmp/stall-series-$i.out 2>&1
  run=$(ls -td runs/*-$STORY | head -1)
  if [[ "$run/result.json" -nt "$MARK" ]]; then ok=$(jq -r '.ok' "$run/result.json" 2>/dev/null)   # a run that made no new bundle must never be read as the previous run (found in P09: ten "runs" were one old bundle)
  else ok="no-new-bundle"; run="(none: see /tmp/stall-series-$i.out)"; fi
  rm -f "$MARK"
  diag=$(grep -c "stall-diag" "$run/ssh.jsonl" 2>/dev/null || true); sdiag=$(grep -c "serial-diag" "$run/ssh.jsonl" 2>/dev/null || true)
  echo "run $i: ok=$ok stall_diagnostics=$diag serial_diagnostics=${sdiag:-0} $run"
  [[ "${diag:-0}" -gt 0 ]] && stalls=$((stalls+1)); [[ "$ok" != "true" ]] && fails=$((fails+1))
done
echo "SERIES $IMG: $N runs, $stalls with a stall, $fails failed (retries=$RETRIES)"
