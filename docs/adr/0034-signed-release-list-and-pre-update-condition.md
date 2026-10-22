# ADR 0034 · A signed release list is checked before any firmware moves, and the check cannot be skipped
Date: 2026-10-22 · Phase: P07a · Status: accepted (P07a plan approved by Nurul 2026-10-22; the widening of patch 0004 approved in chat the same day)

## Context
P07 sent firmware to the device after only a CRC32 check of the package and a Coordinator "may I update now?" decision. Nothing said whether this exact file was meant to be installed (gap 1 of the independent review). The scout inventory of task 3 then showed that the "ask first" unit does not protect every route into pldmd: a second legacy update object has no conditions, the activation property can be set while the unit runs, a missing or incomplete targets file means no unit at all, and the unit did not know which file it was judging.

## Options considered
1. Verify in a new daemon in front of pldmd. More code and a second path to keep in step; rejected.
2. Verify inside the existing PreUpdateTarget unit, and change pldmd so that the unit always runs, gets the hash of the exact bytes it will send, and cannot be skipped. Small, reuses a hook that exists upstream. **Chosen.**
3. Only pass the hash and treat the other routes as accepted risk. Leaves known ways round the check; rejected by Nurul.
4. Package signing inside the PLDM package. DSP0267 does not define it; libpldm checks only a CRC32. Not available.

## Decision
- A detached, Ed25519-signed JSON **release list** (`sentinel.release/v1`): device class, issue and expiry times, a minimum version, the permitted packages by SHA-256 (with the version they claim and, for a way back, the version they roll back from), and a revocation list. The signing key is the **release signer's** key, a different key from the provisioning key.
- The Coordinator method `CheckRelease` reads the list again at every check and fails closed: no key, no list, an unsigned or wrongly signed list, an expired list, an unlisted or revoked package, a version below the minimum (unless the entry is the signed way back from the running version) are all refusals, each with its own reason, written to the signed ledger (`release_checked`, then `update_failed` stage `release`).
- **Freshness (independent review):** the Coordinator remembers the newest `issued` time of any list it accepted (rebuilt from the ledger after a restart) and refuses an older, still-valid list (`stale-list`), so an old list cannot bring back a withdrawn package. Each entry may carry `image_sha256`, the digest of the component image in the package; the activation permit is bound to it (ADR 0035).
- The gate unit `sentinel-update-gate` asks `CheckRelease` first and the usual `Decide` second. A rollback announcement now counts only for the stored rollback package (same SHA-256), so it cannot be used as a pass for another file.
- pldm patch `0004`: (1) pldmd hashes a private copy of the package and sends the device those same bytes, passing `sha256`, `pkgversion` and `size` to the unit; (2) the Activation object cannot be switched to Activating from D-Bus while the unit runs; (3) option `fw-update-require-pre-condition`: an update without a configured unit is refused; (4) option `fw-update-legacy-update`: the legacy object is not created. Our image turns (3) on and (4) off.
- The detail of the routes is private (D-014); the tracked summary is `docs/security/update-paths.md`.

## Consequences
- Every P07 story now publishes a signed list before it starts (the bench acts as the release signer), so older stories keep working with the default `release: signed`.
- Routes outside pldmd (a root shell using `pldmtool`, raw MCTP) are **not** closed by this ADR; they are the job of the device-side activation token (task 4), and root can still bypass everything on the BMC: see docs/security/threat-model.md T1 and T10.
- Emulated only: the key is a test key on the Mac; real custody, rotation and the BMC's root of trust need hardware.
- Patch 0004 is a local change; nothing is posted upstream (D-014).

## Evidence and links
Unit tests `release_test.cpp` (19 cases), parser fuzz run (600 s, 3.08 M runs, 0 crashes, after one finding that is fixed and tested), Python and C++ agreement tests, story E30 (to be run on the new image). docs/phases/P07a-closure-and-bmc-update/LOG.md; docs/security/threat-model.md; docs/security/update-paths.md.
