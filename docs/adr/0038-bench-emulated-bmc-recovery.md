# ADR 0038 · BMC firmware recovery is shown in the emulator by a bench-side watchdog; the hardware path stays open
Date: 2026-10-23 · Phase: P07a · Status: accepted (P07a plan approved by Nurul 2026-10-22; question 5)

## Context
Exit criterion 5: a bad BMC image must not leave the BMC dead. OpenBMC's static layout has dual-image support, boot-source hooks (ABR) and U-Boot boot counters, but QEMU's AST2600 does not model a watchdog that switches the boot source and `ast2600-evb` has one flash chip (docs/phases/P07a-closure-and-bmc-update/RESEARCH-NOTES.md D5).

## Decision
The bench plays the watchdog and the second flash copy: it starts QEMU from image A, waits T = 300 s (about three normal boots) for Redfish, and if it does not answer starts QEMU from image B (the good image); total time must be at most 600 s. Block `lifecycle/bmc-recover`, stories E34/E34b/E34c. Damage forms: the first 2 MiB zeroed (U-Boot) or 2 MiB at 0x100000 (the kernel image).

## Consequences
- Demonstrated in the emulator: three of three runs recovered in 359.5, 362.7 and 388.0 s; the untouched image answered after 48.1 s and was not abandoned.
- **Not shown, stated in every report:** a hardware watchdog, a boot-source switch, secure boot or signature enforcement during recovery, an external-programmer recovery, the OpenBMC update manager's own handling of a failed flash (blocked by D-014), and real recovery time. Exit criterion 5 stays open for hardware.
