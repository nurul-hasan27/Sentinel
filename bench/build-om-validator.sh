#!/usr/bin/env bash
# build-om-validator.sh — download the prometheus/OpenMetrics source (Apache-2.0) and build its validator to bench/.cache/openmetricsvalidator.
# Plain English: fetches the official OpenMetrics checker and compiles it with Go; the source is kept in its own folder under bench/.cache.
# Links: P09 DEVIATIONS 14, docs/clean-room.md, docs/reuse-register.md. Needs: git, go.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
D=bench/.cache/dl-openmetrics; REV="${OM_REV:-b299efb0524d1efa1cb968e44dbb67ef4cf96252}"   # commit used and checked on 2026-11-02
[[ -d $D/src/.git ]] || { mkdir -p "$D"; git clone -q https://github.com/prometheus/OpenMetrics.git "$D/src"; }
git -C "$D/src" fetch -q --depth 1 origin "$REV" 2>/dev/null || true
git -C "$D/src" checkout -q "$REV"
(cd "$D/src/src" && GOFLAGS=-mod=mod go build -o "$ROOT/bench/.cache/openmetricsvalidator" ./cmd/openmetricsvalidator)
echo "built bench/.cache/openmetricsvalidator from prometheus/OpenMetrics $REV"
