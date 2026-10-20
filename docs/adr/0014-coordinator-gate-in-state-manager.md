# ADR 0014 · The Coordinator can veto a host reboot / chassis power cycle (patch to phosphor-state-manager)
Date: 2026-10-20 · Phase: P03 follow-up · Status: accepted

## Context
The Coordinator only answered questions; nothing obeyed it. The state manager already has a precedent for refusing transitions (`check-fwupdate-before-do-transition`).
## Options considered
1. systemd drop-ins with conditions on the reboot targets: rejected (a skipped target still runs its Conflicts, and a failed dependency triggers OnFailure power-off).
2. Marker files read by scripts: rejected (advisory only).
3. A small patch in the state manager that calls `Decide("host.power_cycle")` first (chosen).
## Decision
Optional meson feature `sentinel-coordinator-gate`, enabled by our bbappend. Host transitions other than On/Off and Chassis PowerCycle ask the Coordinator; defer/deny throws `Unavailable`. The gate runs before the BMC-ready check so the refusal is recorded; fails open if the Coordinator is down.
## Consequences
One more patch to carry (`Upstream-Status: Inappropriate` as written; a generic "transition guard" could be proposed later). Not covered: IPMI raw commands and direct systemd access as root. Firmware activation is enforced by the update service in P07. In emulation the BMC never reaches Ready, so "allowed" is judged by the ledger decision.
## Evidence and links
Story E05c (503 + ledger `defer`, then `allow` after release), patches/phosphor-state-manager, image p03d.
