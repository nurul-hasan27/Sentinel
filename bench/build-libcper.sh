#!/usr/bin/env bash
# build-libcper.sh — build libcper's `cper-convert` on the Mac as an independent decoding oracle.
# Plain English: a second, upstream CPER decoder to check ours against. Small (≈ 50 MB incl. build tools), all in
# gitignored bench/.cache/. Needs: git, brew json-c, python3. Apache-2.0 (openbmc/libcper).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; C="$ROOT/bench/.cache"; mkdir -p "$C"
[[ -x "$C/libcper-src/build/cper-convert" ]] && { echo "already built: $C/libcper-src/build/cper-convert"; exit 0; }
python3 -m venv "$C/bvenv" >/dev/null && "$C/bvenv/bin/pip" install -q meson ninja
[[ -d "$C/libcper-src" ]] || git clone -q --depth 1 https://github.com/openbmc/libcper.git "$C/libcper-src"
( cd "$C/libcper-src" && PATH="$C/bvenv/bin:$PATH" meson setup build -Dtests=disabled >/dev/null && PATH="$C/bvenv/bin:$PATH" ninja -C build >/dev/null )
git -C "$C/libcper-src" log -1 --format="libcper %h %cd" ; echo "built: $C/libcper-src/build/cper-convert"
