#!/usr/bin/env bash
# build-spdm-emu.sh — build DMTF spdm-emu (responder + requester) natively on the Mac, with PQC support.
# Plain English: makes the pretend device that answers "who are you / prove it" questions, so the BMC's attestation
# can be tried without real hardware. Test certificates only. See docs/adr/0015 (responder platform).
# Pins: spdm-emu f7fa183 (2026-10-19), libspdm 6cb52f2 (spdm-emu submodule), OpenSSL 45e844f (= 3.5.9, libspdm submodule).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; W="$ROOT/bench/.cache/spdm"; mkdir -p "$W"; cd "$W"
[[ -d src-emu/.git ]] || git clone -q --filter=blob:none https://github.com/DMTF/spdm-emu src-emu
git -C src-emu checkout -q f7fa18367a967a6fde2b2537a457bc374fe81e21
[[ -d src-libspdm/.git ]] || git clone -q --filter=blob:none https://github.com/DMTF/libspdm src-libspdm
git -C src-libspdm checkout -q 6cb52f24dcd44e9f20ef02a1ec59b007cd692086
[[ -d src-openssl/.git ]] || git clone -q --filter=blob:none https://github.com/openssl/openssl src-openssl
git -C src-openssl checkout -q 45e844fa2a14ec92d146bd8f5778ac130b6625fb
D="$W/spdm-emu"; rm -rf "$D"; mkdir -p "$D"
rsync -a --exclude .git src-emu/ "$D/"; rm -rf "$D/libspdm"; mkdir -p "$D/libspdm"
rsync -a --exclude .git src-libspdm/ "$D/libspdm/"
rm -rf "$D/libspdm/os_stub/openssllib/openssl"; mkdir -p "$D/libspdm/os_stub/openssllib/openssl"
rsync -a --exclude .git src-openssl/ "$D/libspdm/os_stub/openssllib/openssl/"
(cd "$D" && patch -p1 < "$ROOT/patches/spdm-emu/0001-build-on-macos-darwin.patch" >/dev/null && patch -p1 < "$ROOT/patches/spdm-emu/0002-sample-device-tampered-measurements.patch" >/dev/null)
mkdir -p "$D/build" && cd "$D/build"
CC=clang cmake -DARCH=aarch64 -DTOOLCHAIN=NONE -DTARGET=Debug -DCRYPTO=openssl -DBUILD_VALIDATOR_SAMPLES=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5 .. >/dev/null
make -j8 >/dev/null
ls -l bin/spdm_responder_emu bin/spdm_requester_emu
