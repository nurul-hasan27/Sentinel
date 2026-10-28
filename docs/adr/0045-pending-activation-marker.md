# ADR 0045 · A pending staged activation survives a BMC reboot (finding F4)
Date: 2026-10-28 · Phase: P09 · Status: accepted (prototype)

## Context
After pass 1 of a staged update the BMC waits for the device to be activated. The waiter was a transient systemd unit (`sentinel-update-window-<time>`), so a BMC reboot between pass 1 and pass 2 lost it. A later permitted activation then ran the new firmware without a fresh trust session, post-update attestation or health window (found in P07a, E31c). Upstream gives no help: pldm 93800 says post-reset activation verification is not implemented, and phosphor-bmc-code-mgmt keeps only priority and purpose across a reboot (scout, 2026-10-28).

## Decision
Pass 1 (`sentinel-update-attest`) writes `/var/lib/sentinel/packages/pending-activation.json` (`device`, `version`, `since`; temporary file then rename) before it starts the waiter. A new oneshot unit `sentinel-update-resume.service` runs at boot after the Coordinator, pldmd and spdmd: if the marker exists and matches the stored `incoming.version` it records `update_wait_resumed` in the ledger and starts the waiter again; otherwise it removes the stale marker. The waiter removes the marker when its wait ends for a decided reason (finished, rolled back, failed, replaced by a newer update) and keeps it when the wait only ran out. Nothing here activates anything.

## Alternatives
- Persist a systemd timer or unit file: more moving parts, same marker needed.
- Change pldmd to keep the pending activation: the right long-term place, but it touches a change under review (93800) and needs upstream coordination (after D-014).

## Consequences
A mid-window reboot starts the waiter again; if the device already runs the awaited version the waiter goes straight to the activation checks (one duplicate `update_activated` entry is possible and is accepted). Limit: the marker is a file the BMC's root can delete; then the old behaviour (unchecked late activation) returns, which the existing heal check on firmware drift still reports. Tests: `orchestrator/tests/test_lifecycle_scripts.py` (5 new); live proof: story E31e.
