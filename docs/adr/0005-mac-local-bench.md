# ADR 0005 · The demo bench runs on the Mac, not the cloud VM
Date: 2026-10-20 · Phase: P01 · Status: accepted

## Context
P01 needs a running BMC for every live demo and test. The cloud VM is billed hourly and credit is limited; the Mac (M1) has QEMU 11.1.2 with `ast2600-evb`.
## Options considered
1. Run the bench on the VM and tunnel the UI (≈ billed hours for every session).
2. Copy the 64 MiB image to the Mac and run QEMU there (one short VM start ≈ $0.01).
## Decision
Option 2. `bench/qemu-local.sh`, sockets in `/tmp/sentinel` (macOS path-length limit), image in gitignored `bench/.cache/`. Measured boot-to-Redfish 40–46 s, faster than the VM's x86 QEMU 8.2.2.
## Consequences
No VM hours in P01. Heavy builds (new images) still need the VM. Boot timing is for this Mac only and is emulated, not hardware.
## Evidence and links
evidence/P01/boot.txt, evidence/P01/run-hello-bmc/env.json, LOG T1–T2.
