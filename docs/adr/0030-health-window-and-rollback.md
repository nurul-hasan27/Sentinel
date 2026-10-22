# ADR 0030 · Health window and rollback as shell programs on the BMC; rollback is an ordinary update
Date: 2026-10-22 · Phase: P07 · Status: accepted

## Context
Nothing upstream confirms or undoes an update after the fact (checked 2026-10-22: no hits in code-mgmt, pldm, docs, Gerrit). The decision must survive a Coordinator restart and be visible in the ledger.
## Options considered
1. A new C++ daemon (more code, harder to change while the design is open).
2. Logic inside the Coordinator (it would need to talk PLDM and spdmd itself).
3. A small shell program under systemd, with the Coordinator holding the facts: it asks `Decide`, writes `Record` entries, and reads `LastAttestation`. (chosen)
## Decision
`sentinel-update-window`: every 3 s the device must answer a PLDM base command, its last attestation must be trusted for the expected version, and no new hold may appear; two bad checks in a row = unhealthy. Healthy for the window (30 s default, a variable): `update_confirmed`. Unhealthy: `Decide(firmware.rollback)`, then the stored rollback package (force flag, previous version) is sent through the same update agent; the post-update check attests the old firmware; then `update_rolled_back` and the `update-rolled-back` hold, which only a named person can release. A rollback that cannot be verified records `update_failed`. The Coordinator accepts only a fixed list of record types (`Record`) and only from root (D-Bus policy); any root process can still write any of those types, and the caller is not recorded. The "named person" of a hold release is free text. A window's lock records its owner's process id; a lock whose owner is gone (killed, or left by a soft reboot) is taken over, so one dead window cannot switch all later windows off.
## Consequences
The package store (new and previous package) is a BMC directory filled by the bench here; a fleet manager would own it in practice. Restarting `spdmd` for a fresh trust session re-attests every SPDM device. Shell is acceptable because the logic is small and the Coordinator keeps the authoritative state; if it grows, split into a daemon.
## Evidence and links
Stories E22b, E23; Coordinator tests `update_test.cpp`.
