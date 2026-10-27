# sentinel-peer (prototype, A2)

**What it is, in one line:** a small service that lets two emulated BMCs watch each other, so the waiting one takes over, with the open leak hold still on, when the active one goes silent.

**Status:** PROTOTYPE, emulator only. Heartbeats travel over the bench host's network ("bench network, not a dedicated link"). Not real hardware, not a replacement for the upstream redundant-BMC design (Gerrit 71535 / 70233, watched, not carried).

## How it works
- Roles Active / Passive with an epoch. Heartbeat every second over HTTP (port 8090 in the guest, forwarded by the bench as 8100+n).
- 5 s of silence: `FailoverImminent` is raised. 10 s later: takeover. Nominal 15 s; measured 18.1-19.2 s in the six final runs with QEMU timing (limit 20 s).
- Split brain: the higher epoch wins; equal epochs: the smaller id wins. A resumed old active that sees an active sibling demotes itself (measured 0.7-5.9 s in the three final runs; one earlier run took 10.3 s against the 10 s limit and is kept in evidence/P08/superseded/). "Both in charge" was seen for 0.0-0.6 s, only with a frozen (paused) BMC; in a real network split both stay Active until they can talk again (ADR 0041).
- Ledger copy: the passive BMC pulls the active's ledger lines over HTTP and checks the hash chain (not the witness protocol, not signed checkpoints; DEVIATIONS 8).
- On takeover the Coordinator method `InheritHolds` writes `peer_takeover` and one `hold_inherited` entry per open hold.
- D-Bus: `xyz.openbmc_project.State.BMC.Redundancy` and `Control.Failover` at `/xyz/openbmc_project/state/bmc/redundancy`. The mutex guards state only; it is never held across network or bus calls.
- Starts only if `/etc/sentinel/peer.conf` exists (the bench writes it).

## Files
`src/peer.{hpp,cpp}` (state machine, ledger copy) · `src/main.cpp` (daemon) · `systemd/` · `dbus/` · `test/peer_test.cpp` (16 tests).
Blocks: `scale/peer-pair`, `scale/peer-leak`, `scale/failover-check`. Stories: E25, E25b. Decision: [ADR 0041](../../docs/adr/0041-peer-failover-prototype.md).
