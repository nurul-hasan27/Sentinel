# Block · lifecycle/bmc-recover
Status: prototype · Features: L6, A2 · Since: P07a · **BENCH-EMULATED, not real BMC hardware**

## In plain words
If a BMC update leaves a damaged image, the BMC must come back from the other copy. Real hardware does it with a hardware watchdog and a second flash chip or partition; QEMU cannot, so here the bench plays the watchdog: it starts the BMC from image A, waits up to a fixed time (300 s, about three normal boots) for the web interface, and if it never answers, starts it from image B. The time to recover is measured. Like a lighthouse with a spare lamp.

## What happens inside
1. The block copies the good image to a temporary image A and damages it (`zero-boot`: the first 2 MiB, which holds U-Boot; `zero-kernel`: 2 MiB at 0x100000, where the kernel image starts; or leaves it alone).
2. It powers QEMU on from A and waits `timeout_s` for Redfish.
3. If A never answers, it stops QEMU and starts it from B (the good image) and waits again.
4. It reports whether the fallback was used, how long it waited on A, and the total time from the first power-on; it checks the total is within `limit_s` and that a good image is *not* abandoned.

## Parameters
`corrupt` (none, zero-boot, zero-kernel), `good_image`, `timeout_s` (300), `limit_s` (600), `lanes`, `prepare` (false). With `prepare: true` (story E39, needs a running BMC and the thermal model) the Coordinator's `PrepareBlindWindow` runs first, the old BMC is stopped, and the block reports how the model rack fared during the whole wait (peak temperature, host work kept, watchdog alarm time); the Coordinator's catch-up is not part of this flow because the emulator's writable state is lost when it is relaunched.

## Requires / provides
Requires nothing; provides `bmc.running`, `bmc.recovered`.

## Engineering detail
Uses `LocalBench.start_qemu / wait_redfish / stop_qemu`. **Honest limits:** a bench-side watchdog relaunching QEMU is not a hardware watchdog, a boot-source switch, secure boot or an external-programmer recovery (exit criterion 5 stays open); QEMU's AST2600 does not model the second flash chip or the boot-source switch; the recovery path of the OpenBMC update manager itself is not exercised (blocked by decision D-014); timings are emulated (TCG).

## Reused vs new code
QEMU `-M ast2600-evb` (reused). New: the block and the bench fallback.

## How it is verified
Story E34 (zero-boot, three runs) and E34b (zero-kernel), E34c (untouched image is not abandoned); block unit tests.
