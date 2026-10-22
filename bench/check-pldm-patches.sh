#!/usr/bin/env bash
# check-pldm-patches.sh — do the carried pldm patches apply, in the order meta-sentinel uses, onto the pinned pldm source?
# Plain English: a quick test on the Mac, before spending VM time, that the patch pile (including the carried Gerrit 93800) fits the pin.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; SRC="${1:-$ROOT/bench/.cache/pldm-src}"; PIN=71b1b2b675
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
git clone -q --shared "$SRC" "$W/pldm"; git -C "$W/pldm" -c advice.detachedHead=false checkout -q "$PIN"; git -C "$W/pldm" config user.email x@x; git -C "$W/pldm" config user.name x
n=0
for p in $(grep -o 'file://[^ ]*\.patch' "$ROOT/meta-sentinel/recipes-phosphor/pldm/pldm_%.bbappend" | sed 's#file://##'); do
  git -C "$W/pldm" apply --index "$ROOT/patches/pldm/$p" || { echo "FAIL: $p does not apply at $PIN"; exit 1; }
  git -C "$W/pldm" commit -qm "$p"; n=$((n+1)); echo "ok: $p"
done
echo "pldm: $n patches apply in order at $PIN"
