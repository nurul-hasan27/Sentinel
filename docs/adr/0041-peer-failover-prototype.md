# ADR 0041 · Backup-BMC failover prototype (`sentinel-peer`)
Date: 2026-10-27 · Phase: P08 · Status: accepted (prototype)

## Context
If the BMC in charge dies while a safety hold (for example a leak) is open, a second BMC should take over without forgetting the hold (A2). OpenBMC has merged interface names for this (`xyz.openbmc_project.State.BMC.Redundancy`, `Control.Failover`), and a public design review (Gerrit 70233) describes about 1 s heartbeats, 5 s of silence as a problem and a 10 s warning; the application behind it is unmerged. We use no code from it.

## Options considered
1. Wait for the upstream redundancy application (not merged; FSI link, not available in the emulator).
2. Our own small pair service on the merged interface names, heartbeat over the bench network, ledger copy by pulling lines.
3. Use the existing witness protocol as the copy channel (the witness is a server that keeps and checks lines and signed notes).

## Decision
Option 2. `daemons/sentinel-peer`: a pure state machine (`PeerMachine`: Active/Passive, epoch, FailoverImminent after 5 s of silence, takeover after 10 s more, higher epoch wins a split brain, equal epochs: smaller id), a checked ledger copy (`PeerLedgerCopy`: each line must continue the hash chain exactly), a tiny HTTP server (heartbeat, ledger lines, state) and the D-Bus daemon. On takeover it calls the Coordinator's new `InheritHolds`, which writes `peer_takeover` and one `hold_inherited` entry per open hold (naming the peer's ledger index) and re-opens the holds; a restart keeps them (`restore()` reads `hold_inherited` like `hold_set`).

## What a real pair needs (not built)
An authenticated, encrypted, dedicated link; signed checkpoints checked on the copy (we check the chain only); fencing of the old Active (we rely on the old one demoting itself when it hears the higher epoch); handling of a network split between two healthy BMCs (both stay Active until they can talk; the higher epoch wins then); code-version match as in the design review; shared state beyond the ledger (sensors, configuration).

## Consequences
- The peer service holds its lock only for state, never across a network call (the first version did, and two BMCs waiting on each other made the takeover about 3 s slower; found in the first E25 runs, LOG).
- Measured takeover 18-20 s on an idle Mac against a 20 s limit (nominal 15 s): the margin is thin, and a loaded Mac makes it worse; evidence runs are taken on an idle machine.
- A configured pair listens on 0.0.0.0:8090 inside the BMC: one more network door, only when `/etc/sentinel/peer.conf` exists (the unit has `ConditionPathExists`).

## Evidence and links
Stories E25 and E25b, C++ tests in `daemons/sentinel-peer/test`, blocks `scale/peer-pair`, `scale/peer-leak`, `scale/failover-check`.
