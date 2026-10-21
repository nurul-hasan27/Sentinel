# ADR 0026 · Fuzzing: two firmware-package parsers, built natively on the Mac, crash details kept private
Date: 2026-10-21 · Phase: P06 · Status: accepted

## Context
H6 asks for a fuzz suite for firmware-image verification. libpldm already ships fuzz targets; pldm's own package parser (`fw-update/package_parser.cpp`) and code-mgmt's manifest/signature reader have none. Apple clang has no libFuzzer; Homebrew LLVM 23.1.2 does (installed, as approved).
## Decision
Two targets, built by `bench/fuzz/build-fuzz.sh`: (1) libpldm's own firmware-update package decoder (its upstream `tests/fuzz/fuzz.c`, libpldm HEAD 2b63034), (2) pldm's package parser at the image's pin 71b1b2b675 with a small harness of ours (shims replace sdbusplus, phosphor-logging and one utility; no upstream file is edited). libpldm needs two tiny shims to build on macOS (`asm/byteorder.h`, `uchar.h`) and its C++ bindings are not built (libc++ rejects its extern "C" includes). Seeds are structurally plausible headers (`make-seeds.py`). Budget: 30 minutes per target, one at a time with the Mac idle. **The third planned target (code-mgmt MANIFEST/signature reader) is cut:** it needs OpenSSL, the logging library and filesystem state stubbed, and the live bad-package story (E18) already exercises that code on the real BMC; this is a deviation from the plan, reported.
Crash inputs and traces (if any) go to `docs/private/fuzz-crashes` (gitignored); tracked documents get counts only.
## Consequences
A clean 30-minute run is evidence of no easy memory error, not of absence. Anything found follows D-014 (shown to the manager first; then the OpenBMC route chosen with Nurul).
## Evidence and links
evidence/P06/fuzz/, `make fuzz-run`.
