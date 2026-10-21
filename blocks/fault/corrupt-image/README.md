# Block · fault/corrupt-image
Status: built · Features: L1, L3, L6 · Since: P07 · Emulated device

## In plain words
Four ways firmware goes wrong inside the accelerator: a bit flips **in flight**, the copy in the **spare bank** is damaged, the **running bank** is damaged, or the **power fails** half way through an update. Like a courier dropping the parcel, the fridge failing, the main shelf collapsing, or a power cut during delivery. The block only injects the fault; what the device and the BMC do about it is what the stories check.

## What happens inside (step by step)
1. `transfer`: the next image the update agent sends has one bit flipped at `offset`; the device's check at VerifyComplete fails, the update fails, the running bank is untouched.
2. `spare-bank`: after a staged update, the stored image is damaged at rest; the device finds out at its next start, ignores the pending image and keeps running the old firmware.
3. `running-bank`: the running image is damaged; at its next start the device fails its self-check and starts the other bank (self-healing on the device).
4. `power-loss`: after `after_chunks` data chunks the device loses power: update state is gone, the half-written transfer is discarded, the device restarts after `dark_s` on the bank it was running.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| where | enum | transfer | which fault |
| offset | int | 4000 | byte offset of the flipped bit (transfer) |
| after_chunks | int | 10 | data chunks before the power fails |
| dark_s | number | 3.0 | how long the device is silent after a power loss |

## Requires / provides
Requires `device.attached`; provides `image.corrupted`.

## Engineering detail
`Accelerator.corrupt_in_flight`, `corrupt_bank`, `cut_power_after`; `Banks.boot()` validates both banks. The device's digest check is the only integrity check inside the device; there is no vendor signature in this emulation.

## Reused vs new code
New (test fault injection only).

## How it is verified
Device unit tests (`emulators/accelerator/tests`); stories E22 (four forms).

## Known limits
Emulated; a bit flip on a real wire would be caught by the link CRC first. Self-healing here is device-side; the BMC does not yet notice a silent revert by itself (see the drift check in LOG.md/BACKLOG).

## History
See LOG.md.
