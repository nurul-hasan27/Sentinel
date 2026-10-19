#!/usr/bin/env bash
# build-image.sh — configure and build the OpenBMC evb-ast2600 image on the VM.
# Plain English: sets build limits that fit a 4-CPU/16 GB machine, then compiles the BMC image.
# Usage: bench/build-image.sh prep    # configure only (fast)
#        bench/build-image.sh build   # run bitbake (hours; run inside tmux)
# See docs/phases/P00-bench/PLAN.md (task 7).
set -euo pipefail
BASE=/srv/sentinel
SRC="$BASE/openbmc"
BLD="$BASE/build/evb-ast2600"
MODE="${1:?usage: build-image.sh prep|build}"

cd "$SRC"
# shellcheck disable=SC1091
set +u; . setup evb-ast2600 "$BLD" >/dev/null; set -u

CONF="$BLD/conf/local.conf"
if ! grep -q '# sentinel-limits' "$CONF"; then
  cat >> "$CONF" <<EOF

# sentinel-limits (added by bench/build-image.sh)
BB_NUMBER_THREADS = "4"
PARALLEL_MAKE = "-j 4"
DL_DIR = "$BASE/downloads"
SSTATE_DIR = "$BASE/sstate-cache"
BB_HASHSERVE_DB_DIR = "$BASE/sstate-cache"
BB_PRESSURE_MAX_MEMORY = "20000"
EOF
fi
echo "configured: $CONF"

if [[ "$MODE" == "build" ]]; then
  echo "bitbake started $(date -u +%FT%TZ)"
  time bitbake obmc-phosphor-image
  echo "bitbake finished $(date -u +%FT%TZ)"
  ls -l "$BLD"/tmp/deploy/images/evb-ast2600/*.static.mtd
fi
