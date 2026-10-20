# Block · fault/restart-coordinator
Status: built · Features: C2, C3 · Since: P03 follow-up · Emulated, not real hardware

## In plain words
Restarts the Safety Coordinator, as after a crash or update, and shows what the new instance remembers. Like a change of shift: does the new duty manager still know the lift is out of service?

## What happens inside (step by step)
1. `systemctl restart sentinel-coordinator` over SSH (dev only).
2. The new daemon reads the ledger and rebuilds open holds and the recent-event window.
3. The block asks `Holds` over D-Bus, reads the new `daemon_started` entry and the key file mode.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| wait_s | int | 20 | time allowed for the service to return |

## Requires / provides
Requires `coordinator.decided`; provides `coordinator.restarted`.

## Engineering detail
`Coordinator::restore()` replays `hold_set`/`hold_released` entries; the key file is created with `open(O_EXCL, 0600)`.

## Reused vs new code
New.

## How it is verified
E05d story live; C++ test `OpenHoldsAndRecentEventsSurviveARestart` and `KeyFile.IsCreatedWithMode0600`.

## Known limits
A hold released while the daemon is down cannot happen (release goes through the daemon). The ledger file itself is trusted to be intact on restart: a broken chain makes the daemon refuse to start (by design).

## History
Added after the P03 review found that holds lived only in memory.
