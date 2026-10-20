# ADR 0011 · Carry unmerged upstream CPER patches through meta-sentinel
Date: 2026-10-20 · Phase: P03 · Status: accepted

## Context
OpenBMC's CPER chain (phosphor-logging 94825–94828/94911, libcper 94085, pldm 94552, bmcweb 93952) is still in review upstream. Without it the BMC cannot turn an accelerator error report into a Redfish log entry.
## Options considered
1. Write our own CPER-to-Redfish path (duplicates upstream work, breaks the reuse rule).
2. Wait for merge (blocks the phase).
3. Carry the open changes as patches with `Upstream-Status: Submitted` (chosen).
## Decision
Patches live in `patches/<repo>/`, applied by bbappends. libcper's tests/ir-tests.c hunk is dropped (does not apply to our pin). We post nothing and comment nowhere upstream (no Gerrit account/CLA yet).
## Consequences
We follow upstream by hand: rebase when pins move. Our AMD decoder is an out-of-tree plugin using the upstream OEM plugin API, so it needs no upstream change.
## Evidence and links
docs/phases/P03-error-intelligence/PATCH-FIT.md, docs/upstream-status.md, docs/reuse-register.md.
