#!/usr/bin/env bash
# build-image.sh — configure and build the OpenBMC evb-ast2600 image on the VM.
# Plain English: sets build limits that fit a 4-CPU/16 GB machine, then compiles the BMC image.
# Usage: bench/build-image.sh prep    # configure only (fast)
#        bench/build-image.sh parse   # + add meta-sentinel and dry-run (no compile)
#        bench/build-image.sh build   # run bitbake (hours; run inside tmux)
# See docs/phases/P00-bench/PLAN.md (task 7).
set -euo pipefail
BASE=/srv/sentinel
SRC="$BASE/openbmc"
BLD="$BASE/build/evb-ast2600"
SENT="${SENTINEL_REPO:-$BASE/sentinel}"   # git clone of this repo on the VM (provides meta-sentinel + patches/)
MODE="${1:?usage: build-image.sh prep|parse|build}"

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
# P06: image variant (default | hardened). Written between markers so a rebuild with another variant replaces it.
VARIANT="${SENTINEL_VARIANT:-default}"
sed -i '/^# sentinel-variant/,/^# end-sentinel-variant/d' "$CONF"
{
  echo "# sentinel-variant"
  echo "SENTINEL_VARIANT = \"$VARIANT\""
  [[ "$VARIANT" == "hardened" ]] && echo "SIGNING_PUBLIC_KEY = \"$SENT/bench/keys/p06-signing.pub\""
  echo "# P09: the OpenBMC tpm2 feature (kernel TPM drivers, tpm2-tools); on the bench the TPM is swtpm"
  echo "require conf/machine/include/tpm2.inc"
  echo "# end-sentinel-variant"
} >> "$CONF"
echo "configured: $CONF (variant $VARIANT)"

# P09 deviations 27/31: SENTINEL_FOOTPRINT=1 records buildhistory (installed package sizes, image info) and
# oe-core's vex.bbclass CVE status file for this build. Off by default; it does not change the image contents.
sed -i '/^# sentinel-footprint/,/^# end-sentinel-footprint/d' "$CONF"
if [[ "${SENTINEL_FOOTPRINT:-0}" == "1" ]]; then
  {
    echo "# sentinel-footprint"
    echo 'INHERIT += "buildhistory vex"'
    echo 'BUILDHISTORY_COMMIT = "0"'
    echo 'BUILDHISTORY_FEATURES = "image"'
    echo "# end-sentinel-footprint"
  } >> "$CONF"
  echo "footprint recording on (buildhistory image + vex)"
fi

# P09: the TPM tools come from meta-security/meta-tpm (the OpenBMC tpm2 feature expects that layer; it is not in the default bblayers.conf)
if [[ -d "$SRC/meta-security/meta-tpm" ]] && ! bitbake-layers show-layers 2>/dev/null | grep -q meta-tpm; then
  bitbake-layers add-layer "$SRC/meta-security/meta-tpm"
fi

# P02: wire in meta-sentinel (idempotent)
if [[ -d "$SENT/meta-sentinel" ]] && ! bitbake-layers show-layers 2>/dev/null | grep -q meta-sentinel; then
  bitbake-layers add-layer "$SENT/meta-sentinel"
fi

if [[ "$MODE" == "parse" ]]; then
  # cheap check (minutes): do the new recipes/patches/packages resolve? No compile.
  bitbake-layers show-layers
  bitbake -p && echo "PARSE OK"
  bitbake -n obmc-phosphor-image 2>&1 | tail -n 5
  bitbake-layers show-recipes 'pldm*' 'mctp*' 'sentinel*' 2>&1 | head -40
fi

if [[ "$MODE" == "build" ]]; then
  echo "bitbake started $(date -u +%FT%TZ)"
  time bitbake obmc-phosphor-image
  echo "bitbake finished $(date -u +%FT%TZ)"
  ls -l "$BLD"/tmp/deploy/images/evb-ast2600/*.static.mtd
fi
