# ADR 0016 · Carry the open SPDM requester chain as patches; add only what is missing
Date: 2026-10-21 · Phase: P04 · Status: accepted

## Context
`openbmc/spdm` has discovery and a Policy object merged, but the libspdm flows (VCA, certificate, CHALLENGE, measurements) and bmcweb ComponentIntegrity are open Gerrit changes by NVIDIA, IBM, Qualcomm, Arm, AMI, Microsoft authors. Two changes compete for CHALLENGE.
## Options considered
1. Write our own spdmd (duplicates, and would collide with the authors).
2. Carry the open changes as patches, rebased onto our pin, and add small local patches (chosen).
## Decision
Patches `patches/spdm/0001–0020, 0023` (rebased with `git rebase --onto`, no conflicts; CHALLENGE from 94634, not the duplicate 94663) and `patches/bmcweb/0002` (88828). Our own: 0021 no `bind()` (EADDRINUSE on the second endpoint), 0022 trust-anchor provisioning, 0024 compile against the pinned phosphor-dbus-interfaces. An image variable `SENTINEL_SPDM_VARIANT` builds either the *fixed* chain or the *unfixed* one (base stack before CHALLENGE, none of our fixes) for the "bug vs fix" view. Nothing is posted upstream; the `bind()` finding is written up privately.
## Consequences
We follow the authors' changes by hand (they change weekly). The carried `SPDMGetSignedMeasurements` asks libspdm for measurements **without** a signature request (see LOG), so measurements are compared but not freshness-proven; the CHALLENGE is the freshness proof. The unmerged stack also did not compile against the pinned PDI (a 7th return value, `object_path`): fixed by 0024.
## Evidence and links
PATCH-FIT.md, LOG.md, docs/upstream-status.md.
