#!/usr/bin/env bash
# build-fd-lib.sh — build the firmware-device shared library (libpldm's pldm_fd + our shim) on the Mac.
# Plain English: compiles libpldm's firmware-update device code into one small library the Python emulator can load.
# Needs libpldm sources in bench/.cache/p06/fuzz/libpldm-src (P06). Output: bench/.cache/p07/libsentinel_fd.dylib
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; L="$ROOT/bench/.cache/p06/fuzz/libpldm-src"; SH="$ROOT/bench/fuzz/shim"; O="$ROOT/bench/.cache/p07"
mkdir -p "$O"
CSRC="$L/src/bcd.c $L/src/control.c $L/src/edac.c $L/src/responder.c $L/src/utils.c $L/src/firmware_device/fd.c $(ls "$L"/src/dsp/*.c | tr '\n' ' ')"
cc -std=gnu17 -O2 -g -fPIC -shared -D_GNU_SOURCE -DLIBPLDM_API_TESTING -include "$L/build/config.h" \
  -I"$L/build/include" -I"$L/include" -I"$L/src" -I"$L/src/firmware_device" -I"$L/polyfills" -I"$SH" \
  $CSRC "$ROOT/emulators/accelerator/fdshim/fd_shim.c" -o "$O/libsentinel_fd.dylib" -Wno-unused-command-line-argument
ls -l "$O/libsentinel_fd.dylib"
