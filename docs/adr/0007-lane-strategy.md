# ADR 0007 · Lane strategy: serial, I²C and USB are all real (emulated), with failover
Date: 2026-10-20 · Phase: P02 · Status: accepted

## Context
The accelerator must reach the BMC over several independent lanes and survive a cut. QEMU upstream has no MCTP-over-I²C endpoint and no MCTP USB device; Nurul made all three lane types a core goal (PLAN Amendment A).
## Options considered
1. Serial lanes only; document I²C/USB as planned (cheap, but drops the project's base idea).
2. Build the OpenBMC QEMU fork and add two small devices that bridge I²C and USB to our emulator (chosen).
3. Renode or real USB gadget on a Linux VM (heavier, not possible on the Mac).
## Decision
- Serial A/B: Linux `mctp-serial` over QEMU UART1/UART2 sockets (kernel DTS patch).
- I²C: new QEMU device `mctp-i2c-bridge` (subtype of the OpenBMC fork's `mctp-i2c-responder`; whole MCTP messages over a socket; the model does I²C framing, PEC and 64-byte fragmentation). BMC side: Linux `mctp-i2c` with an `mctp-i2c-controller` on i2c9 (our DTS patch).
- USB: new QEMU device `usb-mctp` (class 0x14 / protocol 0x01, bulk IN/OUT, DSP0283 header 0x1ab4); BMC side: stock `mctp-usb` (no DTS change: the EVB already enables EHCI).
- Failover: device-side lane manager (retry, switch, resend); `path` failover = two endpoints on the same I²C bus (addresses 0x20 and 0x21).
Patches: `patches/linux/0001-…`, `patches/qemu/0001-mctp-i2c-bridge.patch`, `patches/qemu/0002-usb-mctp-device.patch` (applied to a copy; clones untouched).
## Consequences
All lanes are **emulated, not hardware**; labels: serial A/B = built, I²C = built (QEMU model), USB = built (QEMU model), path failover = built. The QEMU devices exist only in our patched build (`bench/build-qemu-openbmc.sh`, ~10 min, 0.45 GB). They could be proposed to OpenBMC's QEMU fork later after coordinating with its authors.
## Evidence and links
evidence/P02/e01…e07 (E01 1,000 reports; E02 mid-stream cut; E03 10 cuts: median 2,176 ms; E04 I²C 200/200; E05 USB 200/200; E06 serial→I²C→USB failover; E07 path switch), LOG T9–T16.
