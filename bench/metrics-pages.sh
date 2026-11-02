#!/usr/bin/env bash
# metrics-pages.sh — make real /metrics pages on the Mac from the real exporter and saved evidence ledgers, then run the three page validators on them.
# Plain English: the BMC's exporter also runs on a laptop; feeding it ledgers saved from real emulated runs gives the same page the BMC would serve
# (with the cooling unit and power model unreachable). promtool, the OpenMetrics validator and prometheus_client must accept every page and reject a broken one.
# Links: blocks/observe/metrics-check/README.md, P09 DEVIATIONS 14, docs/adr/0042-metrics-exporter.md.
# Usage: bench/metrics-pages.sh <out-dir>   (needs `make cpp-build` exporter and bench/.cache/openmetricsvalidator, see bench/build-om-validator.sh)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
OUT="${1:?out dir}"; mkdir -p "$OUT"
EXP=bench/.cache/daemons-build/sentinel-exporter/sentinel-exporter
[[ -x $EXP ]] || { echo "build the exporter first: make cpp-build" >&2; exit 2; }
BUNDLES=(evidence/P09/final/bad-night-in-the-rack-run1 evidence/P09/final/e42-tpm-ledger-key-clear-run1 evidence/P09/final/e32b-hold-release-redfish-run1 evidence/P09/final/flagship-update-under-fire-run1)
TMP="$(mktemp -d)"; trap 'kill $(jobs -p) 2>/dev/null || true; rm -rf "$TMP"' EXIT
# facility endpoints that refuse at once (port 9 on loopback): the page then reports cdu/power as unreachable, as on a BMC without them
printf '{"cdu_address":"127.0.0.1:9","timeout_ms":300}\n' > "$TMP/facility.json"; : > "$TMP/exporter.conf"
port=19101
: > "$OUT/SOURCES.txt"
for b in "${BUNDLES[@]}"; do
  [[ -f $b/ledger.jsonl ]] || { echo "skip (no ledger): $b" | tee -a "$OUT/SOURCES.txt"; continue; }
  name="$(basename "$b")"
  "$EXP" --config "$TMP/exporter.conf" --ledger "$b/ledger.jsonl" --facility "$TMP/facility.json" --port "$port" 2>"$TMP/$name.err" &
  pid=$!
  for _ in $(seq 50); do curl -s -o /dev/null "http://127.0.0.1:$port/metrics" && break; sleep 0.1; done
  curl -s -D "$TMP/$name.hdr" "http://127.0.0.1:$port/metrics" -o "$OUT/$name.prom"
  kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true
  echo "$name.prom <- exporter $(shasum -a 256 "$EXP" | cut -c1-12) on $b/ledger.jsonl ($(wc -l < "$b/ledger.jsonl") lines); $(grep -i '^content-type' "$TMP/$name.hdr" | tr -d '\r')" >> "$OUT/SOURCES.txt"
  port=$((port + 1))
done
echo "pages:"; cat "$OUT/SOURCES.txt"
.venv/bin/python bench/check-metrics-pages.py "$OUT"/*.prom
