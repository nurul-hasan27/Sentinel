# Block · system/bmc-reboot
Status: built (not yet exercised by a story) · Features: C1 · Since: P01

## In plain words
Restarts the emulated BMC and waits until it answers again. Like power-cycling the guard desk's computer.

## What happens inside
1. operator → qemu-host: reboot request (`graceful`: `systemctl reboot` over SSH; `hard`: QMP `system_reset`) — probe: orchestrator/qmp
2. Redfish goes down, then returns — probe: redfish
3. SSH journal and D-Bus watchers reopen — probes: journal, dbus

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| mode | graceful/hard | graceful | Clean restart vs instant reset |
| timeout_s | integer ≥30 | 300 | Wait limit |

## Requires / provides
Requires and provides `bmc.running`.

## Engineering detail
`bench.LocalBench.reboot`; watchers on the SSH connection are closed before the reboot and reopened after.

## Reused vs new code
Reuses QMP `system_reset`, systemd reboot. New: `bench.reboot`.

## How it is verified
Importable and schema-valid (blocks listing). **Live reboot not yet run** — to be exercised in a P01 task 14 story or P02.

## Known limits
Label: built but unproven live; do not claim reboot timings yet.

## History
—
