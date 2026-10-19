# P00 · Bench and foundations — REPORT

## For a manager (plain words)
We now have a working workshop: a rented cloud Linux machine that built a real OpenBMC firmware image for the AST2600 evaluation board, and an emulator that boots it and answers its standard management web interface (Redfish). Everything is emulated, not real hardware. We also produced the image's parts list (690 packages), checked that the public security flaw CVE-2026-16141 has no upstream fix yet, and recorded every decision and cost. The whole first phase cost about $1.9 of cloud credit. Nothing visual to demo yet; the next phase builds the "show every step" demo engine.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| evb-ast2600 image, Yocto, QEMU, SPDX SBOM | reused as-is | upstream OpenBMC; evidence/P00/ |
| Host setup, build and QEMU scripts | built (ours) | bench/ |
| Repo skeleton, lint, CI stub | built | repo root, .github/workflows/ci.yml |
| meta-sentinel layer | placeholder only (unwired until P02) | meta-sentinel/ |

## Evidence
evidence/P00/: env.json (image SHA-256 fc98dcb4…, QEMU 8.2.2, openbmc 26cceb0), smoke.txt + vm-facts.txt (Redfish HTTP 200, v1.17.0), serial-boot.log, image.manifest, image.spdx.json. Details and verifier review: VERIFY.md.

## What it took
- Ubuntu 24.04 blocked BitBake (AppArmor user namespaces); fixed on the VM with a persisted sysctl after your approval.
- Student quota forced a 4-vCPU VM → first build 545 min.
- `du` on the build tree hung SSH for minutes; avoid it.
- The safety hook blocked commands that merely named the approval script (working as designed).

## Deviations from the plan
- CVE scan moved to P06/H7; meta-sentinel unwired until P02 (both approved by Nurul 2026-10-20, ADR 0002).
- Optional Mac boot test narrowed to a machine-support check (Mac QEMU 11.1.2 lists ast2600-evb).

## Known limits and honest labels
- Emulated, not real hardware. Image is "built"; the single-command `make` path is "prototype": `make bench-up/smoke` exist but were not run yet.
- Not evidenced: CI passing on GitHub, SSH-IP restriction, second idempotent run of setup-host, boot-to-200 time, run bundle under runs/ (arrives in P01).
- Cost is an estimate (≈ $1.9); confirm in the Azure portal. Confirm the VM is deallocated.
- Upstream: CVE-2026-16141 has no merged fix as of 2026-10-20 (docs/upstream-status.md).

## Next phase preview
P01 · Demo spine: trace schema, runner, probes, terminal UI and web console skeleton; first story `hello-bmc`. Much of it can be built on the Mac; the VM is needed only to run the bench.
