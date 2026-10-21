# ADR 0028 · The accelerator becomes a PLDM firmware device with two banks, using libpldm's own responder
Date: 2026-10-22 · Phase: P07 · Status: accepted

## Context
P07 needs something to update. The BMC's update agent (pldmd fw-update, merged) is the update side; nothing in our emulator answered PLDM type 5. QEMU cannot swap the BMC's own flash banks (the AST2600 watchdog/flash model keeps only the enable bit; ast2600-evb has one chip), so the two-bank device has to be the accelerator.
## Options considered
1. Hand-write the whole firmware-device protocol in Python (we already hand-write PLDM base/platform).
2. Reuse libpldm's merged firmware-device responder (`pldm_fd_*`, Apache-2.0 OR GPL-2.0-or-later) through a thin C shim and ctypes. (chosen)
3. Rust `mctp-rs/pldm-fw` (Code Construct) as the device; a second toolchain, no gain.
## Decision
`emulators/accelerator/fdshim/fd_shim.c` wraps `pldm_fd` (built by `bench/build-fd-lib.sh` with the testing ABI, a macOS `endian.h` stand-in). Python (`fd.py`) supplies the callbacks; `banks.py` holds bank A/B, the active pointer, integrity check at verify and boot, and the image format (version, a measurement-changing byte, flags: needs-reset, hangs). An update is written to the bank that is not running; activation flips the pointer; the old bank stays. A power loss mid-transfer discards the half-written data; a damaged running bank makes the device boot the other one. A vendor-defined descriptor "OpenBMC.Name" names the device for the update agent's inventory.
## Consequences
The protocol is libpldm's, so the real pldmd is judged by a real implementation on the other side. The library's activation-method modification is not supported (no `ApplyComplete` modification), so whether an image needs a reset is a property of our image format, and the package's requested method has to match (documented). Package header format 1 only (the agent's legacy decoder). Emulated device, not real hardware.
## Evidence and links
`emulators/accelerator/tests/test_fd.py`, `test_device_firmware.py`; LOG.md (2026-10-22).
