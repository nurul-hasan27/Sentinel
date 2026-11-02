#!/usr/bin/env bash
# build-stock.sh — build the stock OpenBMC evb-ast2600 image (no meta-sentinel, no TPM feature) on the VM, with buildhistory.
# Plain English: the same OpenBMC with none of our additions, so the size of what we add can be compared with a real baseline.
# Separate build directory (/srv/sentinel/build-stock) sharing the download and sstate caches. Run on the VM. Links: P09 deviation 23.
set -euo pipefail
BASE=/srv/sentinel; SRC="$BASE/openbmc"; BLD="$BASE/build-stock/evb-ast2600"
cd "$SRC"; set +u; . setup evb-ast2600 "$BLD" >/dev/null; set -u
CONF="$BLD/conf/local.conf"
if ! grep -q '# stock-limits' "$CONF"; then
  cat >> "$CONF" <<EOF

# stock-limits (bench/build-stock.sh): same machine limits and caches as the Sentinel build, nothing else added
BB_NUMBER_THREADS = "4"
PARALLEL_MAKE = "-j 4"
DL_DIR = "$BASE/downloads"
SSTATE_DIR = "$BASE/sstate-cache"
BB_HASHSERVE_DB_DIR = "$BASE/sstate-cache"
BB_PRESSURE_MAX_MEMORY = "20000"
INHERIT += "buildhistory"
BUILDHISTORY_COMMIT = "0"
BUILDHISTORY_FEATURES = "image"
EOF
fi
echo "stock bitbake started $(date -u +%FT%TZ)"
bitbake obmc-phosphor-image
echo "stock bitbake finished $(date -u +%FT%TZ)"
D="$BLD/tmp/deploy/images/evb-ast2600"; O="$BASE/p09-fp/stock"; rm -rf "$O"; mkdir -p "$O"
cp -L "$D"/obmc-phosphor-image-evb-ast2600.spdx.json "$O/" 2>/dev/null || true
cp "$(ls -t "$D"/*.manifest | head -n 1)" "$O/image.manifest"
cp -r "$BLD/buildhistory/images/evb_ast2600/glibc/obmc-phosphor-image" "$O/buildhistory-image"
ls -l "$D"/*.static.mtd | tee "$O/image-size.txt"
sha256sum "$D"/obmc-phosphor-image-evb-ast2600.static.mtd | tee "$O/image.sha256"
