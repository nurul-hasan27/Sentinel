# P00 · VERIFY

Build: openbmc 26cceb0 · Image sha256: fc98dcb402c14cad867938290c9cad8b98760f1a6a6ede563338b780c8bdee11 · Date: 2026-10-19/20

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | Fresh-host bring-up | `bench/setup-host.sh` (ran twice, idempotent) → `bench/build-image.sh build` → `bench/qemu.sh up` → `bench/qemu.sh smoke` | PARTIAL: scripts ran and passed, but the single-command `make image && make bench-up && make smoke` path is not met (no `make image` target; make wrappers not yet executed) | LOG.md, evidence/P00/smoke.txt |
| 2 | Redfish up | `curl -k https://127.0.0.1:2443/redfish/v1` on the VM via QEMU forward | PASS: HTTP 200, RedfishVersion 1.17.0, Name "Root Service" | evidence/P00/vm-facts.txt |
| 3 | Reproducibility record | `evidence/P00/env.json` | PASS: image SHA-256, QEMU 8.2.2, openbmc commit, host, build minutes | evidence/P00/env.json |
| 4 | SBOM + CVE (deferral approved by Nurul 2026-10-20) | SPDX file; CVE-2026-16141 upstream check | PARTIAL by design (ADR 0002): SBOM = SPDX 3.0, 690 packages; automated CVE scan deferred to P06; Gerrit check: no fix found | evidence/P00/image.spdx.json, docs/upstream-status.md |
| 5 | Cost | docs/COST-LEDGER.md | PASS: ≈ $1.9 for ~10 VM h (estimate; confirm in portal) vs plan 1.5–2.5 | COST-LEDGER.md |

## Raw output (key lines)
```
bitbake finished 2026-10-19T19:34:02Z   (real 544m49s)
-rw-r--r-- 67108864 obmc-phosphor-image-evb-ast2600-20261019103129.static.mtd
SMOKE PASS: ServiceRoot HTTP 200
QEMU emulator version 8.2.2 ... ast2600-evb  Aspeed AST2600 EVB (Cortex-A7)
```
Boot console excerpt: evidence/P00/serial-boot.log. Boot-to-200 time not measured.

## Verifier subagent review
Verifier agent (2026-10-20) found 2 blocking, 8 should-fix items.
- Blocking 1 (CVE scan dropped without approval): resolved: Nurul approved moving the scan to P06 (H7); ADR 0002 accepted.
- Blocking 2 (row 1 overstated): fixed, now PARTIAL.
- Fixed now: make targets copy qemu.sh to the VM first; lint covers bench/*.sh; Makefile help corrected; bench/README written; gerrit.openbmc.org added to clean-room.
- Accepted as known limits (listed in REPORT): meta-sentinel not yet added to the build (nothing to add until P02); env.json lacks Sentinel commit; no runs/ bundle (run-bundle machinery arrives in P01, evidence kept in evidence/P00/); smoke.txt/vm-facts.txt are annotated captures; no evidence for CI-on-push, SSH-IP restriction, idempotent re-run; VM stop time and portal credit left to be confirmed by Nurul.
