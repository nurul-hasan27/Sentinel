# ADR 0032 · How "out of service" is measured, and what hitless means on this BMC
Date: 2026-10-22 · Phase: P07 · Status: accepted

## Context
L7 asks for hitless / live-patch experiments (research). Claims about downtime need a definition, and the AST2600 BMC runs a 32-bit ARM kernel.
## Decision
**Dark time** = the time from the last successful answer before an event to the first successful answer after it. For the accelerator it is measured from the device model's own events (silent to answering). For the BMC it is measured from outside by polling Redfish and SSH every 0.5 s around `systemctl reboot` or `systemctl soft-reboot`. The **maintenance window** of an update is the time the device has to be taken out of service: for a one-step update from the first byte to the device answering on the new firmware, for a staged update only from the reset to the device answering (the transfer ran while it kept working).
Findings (public sources, checked 2026-10-22): kernel live-patching is not offered on 32-bit ARM (`arch/arm` does not select HAVE_LIVEPATCH), so a live kernel patch is not a path for this BMC; systemd `soft-reboot` (v254+, oe-core has 261) restarts user space and keeps the kernel, so it can shorten a user-space update but cannot apply a kernel or bootloader update; no OpenBMC work on soft-reboot or kexec was found. Measured numbers are in the P07 REPORT.
## Consequences
All timings are emulated (QEMU TCG on a laptop): ratios are meaningful, absolute seconds are not hardware numbers. On a real management link a firmware transfer takes minutes, so the saving of staging is larger than the emulation shows. "Hitless" is not claimed for anything.
## Evidence and links
Stories E20, E20b (device), E23c (BMC).
