# Block · lifecycle/dark-time
Status: built (device) · prototype (BMC soft-reboot) · Features: L2, L7 · Since: P07 · Emulated timings only

## In plain words
Times how long something is out of service. For a firmware update: how long the device had to be taken out of service, compared between a **one-step** update (the device is committed from the first byte) and a **staged** one (the long transfer runs while the device keeps working; only the reset counts). For the BMC itself: how long its web interface and shell are unreachable during a full reboot compared with a **soft reboot** (user-space restart, kernel stays). Like timing how long a shop's door is locked: the whole renovation or only the swap of the sign.

## What happens inside (step by step)
1. `target: device`: reads the emulated device's events since the update started and computes transfer time, maintenance window and device silent time.
2. `target: bmc`: polls Redfish and SSH from the host every 0.5 s, runs `systemctl reboot` or `systemctl soft-reboot` on the BMC, and reports last-answer-before to first-answer-after for each.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| target | enum | device | `device` or `bmc` |
| method | enum | reboot | `reboot` or `soft-reboot` (bmc only) |
| runs | int | 1 | repetitions (bmc only) |
| timeout_s | int | 300 | per restart |

## Requires / provides
Requires `bmc.running`; provides `timing.measured`.

## Engineering detail
Definition of "dark time" (ADR 0032): last successful answer before to first successful answer after. "BMC Ready" in OpenBMC is a state (bmc-boot-ready design); here the web interface and the shell stand in for it. Kernel live-patching is not available on 32-bit ARM (the architecture does not select HAVE_LIVEPATCH); `soft-reboot` keeps the kernel, so it cannot apply a kernel or bootloader update.

## Reused vs new code
systemd soft-reboot (reused); everything else is new.

## How it is verified
Stories E20, E20b (device), E23c (BMC).

## Known limits
Emulation (QEMU TCG on a laptop): ratios are meaningful, absolute seconds are not hardware numbers. On a real management link a firmware transfer takes minutes, so the saving of staging is much larger than shown.

## History
See LOG.md.
