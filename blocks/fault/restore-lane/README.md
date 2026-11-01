# Block · fault/restore-lane
Status: built (proven live in E01–E03, 2026-10-20) · Features: S5 · Since: P02 · Emulated, not real hardware

## In plain words
Repairs a cut lane so traffic can use it again. Like splicing the phone line back together.

## What happens inside
1. emu-gpu → lane: cut flag cleared; the lane manager marks the lane eligible again (probe: emulator)

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| lane | serial-a/serial-b/i2c/usb | serial-a | Which lane to repair |

## Requires / provides
Requires `lane.cut`; provides `lane.restored`.

## Engineering detail
The lane manager keeps using the current lane until it fails (no automatic fail-back).

## Reused vs new code
New (tiny).

## How it is verified
Pending live runs.

## Known limits
No automatic fail-back to the original lane yet. The time to traffic after a restore is asserted by the next `signal/cper-replay` (`traffic_within_s`), because traffic needs a report to be sent.

## History
—
