# Block · signal/accelerator
Status: built (proven live in E01–E03, 2026-10-20) · Features: S3, S4, S5 · Since: P02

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
| primary_lane, second_lane, third_lane | serial-a / serial-b / i2c / i2c-b / usb / none | serial-a, serial-b, none | Lanes to attach, in failover order. `i2c-b` is a second endpoint on the same I²C bus (path switch). I²C and USB need the patched OpenBMC QEMU (`bmc-boot` with `lanes: all`) |
| retries, ack_timeout_s | int, number | 1, 2.0 | Failover tuning (default raised from 1.0 to 2.0 s in P06: three E01 runs of 1,000 reports each left 8, 8 and 4 reports unconfirmed at 1.0 s and 2, 1 and 1 at 2.0 s). The BMC can stall for up to ~3 s when the host computer is busy or the BMC has just booted (docs/phases/P05-facility/LATENCY.md), so stories that cut cables set `ack_timeout_s: 4.0` explicitly. A warning event is shown when the host is busy |
| require_discovery | bool | true | Fail if the BMC never asks us anything |

## Requires / provides
Requires `bmc.running` (booted with `lanes: true`); provides `device.accelerator`.

## Engineering detail
`bench.start_accelerator`, `emulators/accelerator/{mctp,pldm,device,lanemanager}.py`. QEMU maps UART1/UART2 to unix sockets (`bench/qemu-local.sh LANES=1`); the image needs the P02 kernel patch (UART1/UART2 enabled) and `mctpd`/`pldmd`.

## Reused vs new code
Reuses the Linux mctp-serial driver, mctpd, pldmd. New: the whole host-side endpoint (framing written from kernel semantics; see LOG T2).

## How it is verified
Unit tests (framing vs kernel semantics and pymctp FCS oracle, PLDM layouts, loopback) pass. Live: E01–E07 (evidence/P02/).

## Known limits
Needs the P02 image (UART1/UART2, mctpd, pldmd). Lanes are emulated: serial = QEMU UART sockets; I²C and USB = QEMU devices we added (patches/qemu/), verified in E04–E07.

## History
pymctp's serial framing did not match the kernel (no byte-stuffing), so framing was written from the kernel source (LOG T2).
