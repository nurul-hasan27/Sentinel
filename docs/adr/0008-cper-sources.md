# ADR 0008 · CPER records: our own deterministic builder, checked against libcper
Date: 2026-10-20 · Phase: P02 · Status: accepted

## Context
Demos need realistic, reproducible CPER error reports, including an AMD-format one. libcper's generator fills random fields and has no AMD section; AMD's CPER support in libcper was proposed (Gerrit 75550) and abandoned.
## Options considered
1. libcper `cper-generate` (random timestamps/values, no AMD).
2. Hand-built records from public specs, cross-checked by libcper as an independent decoder (chosen).
## Decision
`emulators/accelerator/cper.py` builds three deterministic samples (HBM uncorrectable via the AMD GPU non-standard section from the public Linux `amd_cper.h`; PCIe error; corrected cache error) and decodes any record into fields with byte ranges. libcper `cper-convert` (built by `bench/build-libcper.sh`) is the oracle in tests.
## Consequences
The oracle found two real bugs (binary vs BCD timestamp, swapped PCIe version bytes). libcper reports the AMD section as unknown, which demonstrates the gap; upstreaming an AMD decoder is a separate, coordinated step. All AMD values are synthetic samples; no AMD-internal information is used.
## Evidence and links
emulators/accelerator/tests/test_cper.py, evidence/P02/cper-oracle-tests.txt, LOG T3.
