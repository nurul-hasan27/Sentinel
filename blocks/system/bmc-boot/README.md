# Block · system/bmc-boot
Status: built · Features: C1 · Since: P01

## In plain words
Switches the emulated BMC on and waits until it is ready to answer. Like turning on the night-guard desk and waiting for someone to pick up the phone. Emulated, not real hardware.

## What happens inside
1. operator → qemu-host: start QEMU (`qemu-local.sh up`) — probe: orchestrator
2. bmc-uboot → bmc-linux → bmc-systemd: boot milestones read from the serial console — probe: emulator
3. QEMU control channel connects; VM status recorded — probe: qmp
4. Wait for Redfish ServiceRoot 200, then open SSH journal and D-Bus watchers — probes: redfish, journal, dbus
```mermaid
sequenceDiagram
  operator->>qemu-host: start
  qemu-host->>bmc-uboot: power on
  bmc-uboot->>bmc-linux: kernel
  bmc-linux->>bmc-systemd: userspace
  bmc-systemd->>bmcweb: Redfish ready
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| timeout_s | integer ≥30 | 300 | How long to wait for Redfish |
| execute_in_place | on/off | off | QEMU XIP option (faster flash, untested for our image) |

## Requires / provides
Requires nothing. Provides `bmc.running`.

## Engineering detail
`bench.LocalBench.start_qemu/wait_redfish/open_ssh_probes`; QEMU `-M ast2600-evb`, user networking with host forwards (SSH 2222, HTTPS 2443), serial and QMP unix sockets in `/tmp/sentinel` (macOS path-length limit). Mapping rules: `orchestrator/mappings/boot.yaml`.

## Reused vs new code
Reuses QEMU, the OpenBMC image, asyncssh, qemu.qmp, httpx. New: the glue in `bench.py`.

## How it is verified
`stories/hello-bmc.yaml` (expect `redfish_ready == true`); live pytest `test_live_hello.py`.

## Known limits
Boot is ~46 s on an M1 Mac (TCG); the console may not have reached the login prompt when Redfish first answers.

## History
Mac QEMU boot proved faster than the cloud VM (LOG 2026-10-20 T2).
