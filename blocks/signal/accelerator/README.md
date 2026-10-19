# Block · signal/accelerator
Status: prototype (becomes built after the live E01–E03 runs pass) · Features: S3, S4, S5 · Since: P02

## In plain words
Plugs an emulated accelerator (a fake GPU-like device) into the BMC over one or two cables and waits until the BMC has introduced itself. Like plugging a smoke detector into the building's alarm panel and waiting for the panel to say hello. Emulated, not real hardware.

## What happens inside
1. emu-gpu → lane: the host-side endpoint (MCTP EID 9) connects to QEMU's UART sockets (probe: wire)
2. BMC → emu-gpu: mctpd/pldmd send discovery requests (GetTID, GetPLDMTypes…) which our terminus answers (probes: wire, journal)
3. The dual-lane manager is installed for the next blocks

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| vendor | amd/generic | amd | Sample record family |
| primary_lane, second_lane | serial-a/serial-b/i2c/usb/none | serial-a, serial-b | Lanes to attach; i2c/usb arrive later in P02 |
| retries, ack_timeout_s | int, number | 1, 1.0 | Failover tuning |
| require_discovery | bool | true | Fail if the BMC never asks us anything |

## Requires / provides
Requires `bmc.running` (booted with `lanes: true`); provides `device.accelerator`.

## Engineering detail
`bench.start_accelerator`, `emulators/accelerator/{mctp,pldm,device,lanemanager}.py`. QEMU maps UART1/UART2 to unix sockets (`bench/qemu-local.sh LANES=1`); the image needs the P02 kernel patch (UART1/UART2 enabled) and `mctpd`/`pldmd`.

## Reused vs new code
Reuses the Linux mctp-serial driver, mctpd, pldmd. New: the whole host-side endpoint (framing written from kernel semantics; see LOG T2).

## How it is verified
Unit tests (framing vs kernel semantics and pymctp FCS oracle, PLDM layouts, loopback) pass. Live behaviour with the new image: pending P02 tasks 9–12.

## Known limits
Needs the rebuilt image. Only the two serial lanes exist until the I²C/USB tasks.

## History
pymctp's serial framing did not match the kernel (no byte-stuffing), so framing was written from the kernel source (LOG T2).
