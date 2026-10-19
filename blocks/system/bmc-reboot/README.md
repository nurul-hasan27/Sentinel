# Block · system/bmc-reboot
Status: built (proven live in story reboot-check, 2026-10-20) · Features: C1 · Since: P01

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
`stories/reboot-check.yaml` run live: hard reset 67.5 s, graceful restart 80.3 s, Redfish 200 after each (evidence/P01/run-reboot-check/).

## Known limits
Timings are emulated (QEMU TCG on an M1 Mac), not hardware.

## History
—
