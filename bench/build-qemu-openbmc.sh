#!/usr/bin/env bash
# build-qemu-openbmc.sh — build the OpenBMC fork of QEMU (arm-softmmu only) on the Mac, plus Sentinel's patches.
# Plain English: upstream QEMU has no MCTP-over-I2C device; the OpenBMC fork does. We build it here and add our own
# small devices (patches/qemu/) that bridge I2C and USB lanes to the emulated accelerator. Never edits the clone:
# the clone stays pristine; patches are applied to a copy (bench/.cache/qemu-build).
# Disk: clone ~0.2 GB + build ~2-3 GB, all in gitignored bench/.cache/. CPU: ~20-40 min on an M1.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; C="$ROOT/bench/.cache"
SRC="$C/qemu-openbmc"; BLD="$C/qemu-build"
QEMU_PIN="${QEMU_PIN:-bd409751e8363a3bf1af699b402de840a54677aa}"   # openbmc/qemu master of 2026-08-07; our patches are written against it
if [[ ! -d "$SRC/.git" ]]; then
  git init -q "$SRC" && git -C "$SRC" remote add origin https://github.com/openbmc/qemu.git
  git -C "$SRC" fetch -q --depth 1 origin "$QEMU_PIN" && git -C "$SRC" checkout -q FETCH_HEAD
fi
"$ROOT/bench/build-libcper.sh" >/dev/null 2>&1 || true            # creates $C/bvenv (meson + ninja)
export PATH="$C/bvenv/bin:$PATH"
shopt -s nullglob
if [[ "${INCREMENTAL:-0}" == "1" && -f "$BLD/out/build.ninja" ]]; then
  # reset only the files our patches touch (from the pristine clone), re-apply the patches, rebuild what changed
  for p in "$ROOT"/patches/qemu/*.patch; do
    grep '^+++ ' "$p" | sed 's#^+++ b/##' | while read -r f; do
      if [[ -f "$SRC/$f" ]]; then cp "$SRC/$f" "$BLD/src/$f"; else rm -f "$BLD/src/$f"; fi
    done
  done
  for p in "$ROOT"/patches/qemu/*.patch; do echo "applying $(basename "$p")"; (cd "$BLD/src" && patch -p1 < "$p"); done
  cd "$BLD/out"
  ninja -j"$(sysctl -n hw.ncpu)" qemu-system-arm 2>&1 | tail -5
  ls -l "$BLD/out/qemu-system-arm" && "$BLD/out/qemu-system-arm" --version | head -1
  exit 0
fi
rm -rf "$BLD"; mkdir -p "$BLD"; rsync -a --exclude .git "$SRC/" "$BLD/src/"
for p in "$ROOT"/patches/qemu/*.patch; do echo "applying $(basename "$p")"; (cd "$BLD/src" && patch -p1 < "$p"); done
mkdir -p "$BLD/out" && cd "$BLD/out"
"$BLD/src/configure" --target-list=arm-softmmu --disable-docs --disable-werror --disable-guest-agent --disable-tools \
  --disable-vnc --disable-gtk --disable-sdl --disable-cocoa --disable-curses --disable-opengl 2>&1 | tail -5
ninja -j"$(sysctl -n hw.ncpu)" qemu-system-arm 2>&1 | tail -3
ls -l "$BLD/out/qemu-system-arm" && "$BLD/out/qemu-system-arm" --version | head -1
