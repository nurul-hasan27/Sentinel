#!/usr/bin/env bash
# build-fuzz.sh — build the P06 fuzz targets natively on the Mac with Homebrew LLVM (Apple clang has no libFuzzer).
# Plain English: compiles two parsers of firmware packages together with sanitizers so random inputs can reveal memory errors.
# Targets: libpldm-package (libpldm's own firmware-update package decoder, its upstream fuzz.c) and pldm-package-parser (pldm's wrapper, our harness).
# Needs: Homebrew llvm, libpldm and pldm sources in bench/.cache/p06/fuzz (see docs/phases/P06-shield/LOG.md). Output: bench/.cache/p06/fuzz/fuzz-*.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; F="$ROOT/bench/.cache/p06/fuzz"; SH="$ROOT/bench/fuzz/shim"; L="$F/libpldm-src"
CLANG=/opt/homebrew/opt/llvm/bin/clang; CLANGXX=/opt/homebrew/opt/llvm/bin/clang++
CSRC="$L/src/bcd.c $L/src/control.c $L/src/edac.c $L/src/responder.c $L/src/utils.c $(ls $L/src/dsp/*.c | tr '\n' ' ')"
CFLAGS="-std=gnu17 -O1 -g -D_GNU_SOURCE -DLIBPLDM_API_TESTING -fsanitize=address,undefined -fno-omit-frame-pointer -include $L/build/config.h -I$L/build/include -I$L/include -I$L/src -I$L/tests -I$L/polyfills -I$SH"
# 1) libpldm's own target (tests/fuzz/fuzz.c)
$CLANG $CFLAGS -fsanitize=fuzzer $CSRC "$L/tests/fuzz/fuzz.c" -o "$F/fuzz-libpldm-package"
# 2) pldm's parser: libpldm as instrumented C objects, parser + harness as C++
mkdir -p "$F/obj"; for s in $CSRC; do $CLANG $CFLAGS -fsanitize=fuzzer-no-link -c "$s" -o "$F/obj/$(basename "$s").o"; done
$CLANGXX -std=c++23 -O1 -g -fsanitize=address,undefined,fuzzer -fno-omit-frame-pointer -include "$SH/prelude.hpp" -I"$SH" -I"$F/pldm-src" -I"$L/build/include" -I"$L/include" -I"$L/polyfills" \
  "$F/pldm-src/fw-update/package_parser.cpp" "$ROOT/bench/fuzz/harness/pldm_package_parser_fuzz.cpp" "$F"/obj/*.o -o "$F/fuzz-pldm-package-parser"
ls -l "$F"/fuzz-*
