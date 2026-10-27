#!/usr/bin/env bash
# run-story-evidence.sh <story> — run one story live on the Mac bench and copy its curated bundle to evidence/<phase>/.
# Plain English: runs a story, checks the run is valid, and keeps the small, useful files as evidence.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
STORY="$1"; PHASE="${PHASE:-P02}"; NAME="$(basename "$STORY" .yaml)"
[[ -z "$(git status --porcelain -- . ':!evidence')" ]] || { echo "refusing: working tree is not clean (commit first so the evidence names a real build)" >&2; exit 2; }
"$ROOT/bench/qemu-local.sh" down >/dev/null 2>&1 || true
MARK="$(mktemp)"; sleep 1
.venv/bin/sentinel run "$STORY" ${SENTINEL_SETS:-} > "/tmp/$NAME.out" 2>&1 || true
RUN="$(ls -td runs/*-"$NAME" | head -1)"
# a run that never started (bad --set, validation error) must not be mistaken for the previous run of the same story (found in P06: six "runs" were copies)
[[ "$RUN/result.json" -nt "$MARK" ]] || { rm -f "$MARK"; echo "refusing: sentinel run did not produce a new run bundle (see /tmp/$NAME.out)" >&2; exit 3; }
rm -f "$MARK"
OK="$(jq -r .ok "$RUN/result.json")"
.venv/bin/sentinel validate-run "$RUN" | tail -1
D="evidence/$PHASE/final/$NAME${EVID_SUFFIX:-}"; mkdir -p "$D"
for f in trace.jsonl result.json env.json summary.md terminal.cast journal.jsonl ledger.jsonl ledger.pub ledger.witness.json witness-copy.jsonl ssh.jsonl thermal.json power.json; do [[ -f "$RUN/$f" ]] && cp "$RUN/$f" "$D/"; done
cp "$RUN"/wire/*.pcap "$D/" 2>/dev/null || true
echo "$NAME ok=$OK run=$RUN image=$(jq -r .image_sha256 "$RUN/env.json" | cut -c1-12)"
"$ROOT/bench/qemu-local.sh" down >/dev/null 2>&1 || true
[[ "$OK" == "true" ]]
