#!/usr/bin/env bash
# rebuild-and-fetch.sh — sync this repo's layer/daemons/patches to the VM, build the image, copy it to bench/.cache/<name>.static.mtd.
# Plain English: one command for the "edit, rebuild, try on the Mac" loop. The VM must be running (az vm start ...).
# Usage: [SENTINEL_VARIANT=hardened] bench/rebuild-and-fetch.sh <image-name>   e.g. evb-ast2600-p05
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
K="$HOME/.ssh/sentinel_azure"; H="nurul@$(az vm show -d -g rg-sentinel -n sentinel-vm --query publicIps -o tsv)"; NAME="${1:?image name}"
rsync -a --delete -e "ssh -i $K -o StrictHostKeyChecking=no" daemons meta-sentinel patches "$H:/srv/sentinel/sentinel/"
rsync -a -e "ssh -i $K -o StrictHostKeyChecking=no" bench/keys bench/build-image.sh "$H:/srv/sentinel/sentinel/bench/"
ssh -i "$K" "$H" "cd /srv/sentinel/sentinel && SENTINEL_VARIANT=${SENTINEL_VARIANT:-default} SENTINEL_FOOTPRINT=${SENTINEL_FOOTPRINT:-0} SENTINEL_REPO=/srv/sentinel/sentinel bash bench/build-image.sh build > /srv/sentinel/build-$NAME.log 2>&1; grep -n '^ERROR' /srv/sentinel/build-$NAME.log | head -5; tail -n 2 /srv/sentinel/build-$NAME.log | cut -c1-100"
scp -q -i "$K" "$H:/srv/sentinel/build/evb-ast2600/tmp/deploy/images/evb-ast2600/obmc-phosphor-image-evb-ast2600.static.mtd" "bench/.cache/$NAME.static.mtd"
echo "copied bench/.cache/$NAME.static.mtd"
