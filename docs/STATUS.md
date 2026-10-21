# Status (keep under 40 lines — loaded every session)

- Current phase: P04 CLOSED (tag phase-04-done); P05 not planned yet
- Approved phases: P00, P01, P02, P03, P04
- Last closed phase: P04 (2026-10-21)
- Milestones: M1 (after P03) · M2 pitch cut (after P05) · M3 complete (after P09)
- Open decisions: see the latest PLAN.md "Questions for Nurul"
- Blockers: none
- Next action: Nurul pushes (repo private until the pldmd report is sent; SPDM findings stay in docs/private), then runs /phase-plan P05. P05 must pick up the P04 backlog items (SSE push events, ack-latency spikes, tests/ for older blocks).
- Cloud host: sentinel-vm DEALLOCATED; spend so far ~$1.9 (P00) + ~$0.01 (P01) + ~$0.15 (P02) + ~$0.30 (P03) + ~$0.32 (P04). Lanes run on the Mac (bench/qemu-local.sh; patched QEMU via bench/build-qemu-openbmc.sh).
