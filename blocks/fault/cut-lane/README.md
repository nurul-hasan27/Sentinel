# Block · fault/cut-lane
Status: built (proven live in E01–E03, 2026-10-20) · Features: S5 · Since: P02 · Emulated, not real hardware

## In plain words
Breaks one lane between the accelerator and the BMC: bytes sent on it vanish. Like cutting one of two phone lines to the night guard.

## What happens inside
1. emu-gpu → lane: frames are still produced and captured (marked LOST) but never reach QEMU (probe: wire, emulator)

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| lane | serial-a/serial-b/i2c/usb | serial-a | Which lane to cut |

## Requires / provides
Requires `device.accelerator`; provides `lane.cut`.

## Engineering detail
Sets `Lane.cut` in the emulator; incoming bytes are discarded too. This is a software cut at the host side of the cable, not a QEMU-level fault.

## Reused vs new code
New (tiny).

## How it is verified
Unit test (cut lane times out and records loss); live E02/E03 pending.

## Known limits
Models a clean cable cut only (no partial corruption or noise).

## History
—
