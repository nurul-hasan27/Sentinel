# Block · fault/restore-lane
Status: prototype (becomes built after the live E01–E03 runs pass) · Features: S5 · Since: P02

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
No automatic fail-back to the original lane yet.

## History
—
