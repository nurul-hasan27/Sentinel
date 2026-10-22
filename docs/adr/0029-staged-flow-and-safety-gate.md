# ADR 0029 · Staged update by carrying pldm Gerrit 93800; the safety gate is pldm's PreUpdateTarget unit
Date: 2026-10-22 · Phase: P07 · Status: accepted

## Context
Staged (two-pass) updates were proposed on the OpenBMC list in 2025; Intel's pldm change 93800 ("wait for manual activation") and bmcweb 95483 are open. pldm already runs a systemd unit before (`PreUpdateTarget`) and after (`PostUpdateTarget`) an update; a failed pre-unit stops the update, pldmd sets no timer of its own.
## Options considered
1. Write our own two-pass logic (duplicates work in flight).
2. Carry 93800 as a patch and use the merged unit hooks. (chosen)
3. Hold activation only in our Coordinator (advisory).
## Decision
`patches/pldm/0003-fw-update-wait-for-manual-activation-93800.patch` (three hunks moved by hand to our pin 71b1b2b675; author kept). The gate is `sentinel-update-gate@.service` (TimeoutStartSec=30): it asks the Coordinator `firmware.stage` for OnReset updates (copying into the spare bank disturbs nothing), `firmware.activate` for updates that switch the device, `firmware.rollback` while a rollback runs. Only `allow` lets the update start. Activation of staged firmware is done by the BMC (`sentinel-device-reset`, Coordinator `firmware.activate`, then a GPIO output); the bench carries out the reset the BMC requests.
## Known edges (found by the independent review, fixed or stated)
- The gate sees the requested apply time, not what the package does. A staging request whose package activates itself would switch the device; the post-update unit now notices that the device already runs the awaited firmware and checks it as an activation (detection, not prevention).
- `firmware.rollback` is an explicit rule (`rollback-always-allowed`): putting the previous firmware back is allowed even with a leak, a hold or a quarantine open, so a bad update can always be undone. The announcement of a rollback is good for exactly one update (the gate consumes it), needs the window's lock and expires after 15 minutes, so it cannot be used as a pass for another update.
- The gate covers the component names listed in `fw-update-targets.json` (the device and its component object). Activation of staged firmware is gated through `sentinel-device-reset`; any other way to reset the device switches it and is only noticed afterwards (firmware drift record).
## Consequences
Everything that can run unattended is enforced on the BMC and recorded in the signed ledger. The reset line is an emulated pin; on a real board the same decision would drive the real line. Nothing is posted upstream (D-014); test results can be offered to the patch's authors after the manager has been asked.
## Evidence and links
Stories E20, E21; `patches/pldm/0003`; docs/upstream-status.md.
