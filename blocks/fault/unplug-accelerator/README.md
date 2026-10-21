# Block · fault/unplug-accelerator
Status: built · Features: S5 · Since: P05

## In plain words
Disconnects the pretend accelerator completely, like pulling a card out of its slot, so that a different part can be plugged in. Used by the flagship story between the error-report act and the forged-part act. Emulated, not real hardware.

## What happens inside (step by step)
1. operator → emu-gpu: the emulator closes both lane connections and the wire captures.
2. The BMC keeps what it learned about the old device until it restarts, which is why the story reboots the BMC next.

## Parameters
None.

## Requires / provides
Requires `device.accelerator`. Provides `device.unplugged`.

## Engineering detail
`LocalBench.stop_accelerator()`: stops SPDM devices, closes the Accelerator and lane writers, closes pcaps.

## Reused vs new code
New, six lines on top of existing bench code.

## How it is verified
`blocks/fault/unplug-accelerator/tests`; story `bad-night-in-the-rack`.

## Known limits
The BMC is not told; mctpd keeps the old endpoint until restart.

## History
Found needed while building the flagship: a device plugged into a lane that already had a known endpoint was never discovered within 120 s (LOG.md).
