#!/usr/bin/env bash
# export-rootfs.sh <name> — copy the VM's current image rootfs (tar.gz) and image SBOM (SPDX 3) to bench/.cache/p06/export/ for the scanners.
# Plain English: the secret scanner and the CVE watch read the finished image's files and parts list on the laptop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; NAME="${1:?name}"; K="$HOME/.ssh/sentinel_azure"
H="nurul@$(az vm show -d -g rg-sentinel -n sentinel-vm --query publicIps -o tsv)"; mkdir -p "$ROOT/bench/.cache/p06/export"
ssh -i "$K" -o StrictHostKeyChecking=no "$H" "R=/srv/sentinel/build/evb-ast2600/tmp/work/evb_ast2600-openbmc-linux-gnueabi/obmc-phosphor-image/1.0/rootfs; tar -C \$R -czf /tmp/rootfs-$NAME.tar.gz . ; cp /srv/sentinel/build/evb-ast2600/tmp/deploy/spdx/3.0.1/evb_ast2600/image/obmc-phosphor-image-evb-ast2600-image.spdx.json /tmp/image-$NAME.spdx.json"
scp -q -i "$K" "$H:/tmp/rootfs-$NAME.tar.gz" "$H:/tmp/image-$NAME.spdx.json" "$ROOT/bench/.cache/p06/export/"
ls -l "$ROOT"/bench/.cache/p06/export/*"$NAME"*
