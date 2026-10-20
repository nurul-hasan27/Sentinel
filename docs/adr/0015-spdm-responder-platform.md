# ADR 0015 · The pretend SPDM devices run natively on the Mac (DMTF spdm-emu + libspdm 4.0)
Date: 2026-10-21 · Phase: P04 · Status: accepted

## Context
Trust needs devices that answer SPDM (certificates, challenge, measurements). DMTF's `spdm-emu` is the reference responder. The Mac has no Docker and an ARM Linux guest would cost 1–2 VM hours.
## Options considered
1. A small Linux guest (qemu-aarch64 + Yocto image with spdm-emu, `MCTP_KERNEL` transport) — heavy, VM time.
2. Our own responder on libspdm — duplicates DMTF's code.
3. Build DMTF's `spdm-emu` natively on macOS (chosen).
## Decision
`bench/build-spdm-emu.sh` builds spdm-emu f7fa183 + libspdm 6cb52f2 (4.0.0-rc3) + OpenSSL 3.5.9 with `-DTOOLCHAIN=NONE` and two small patches (`patches/spdm-emu/`): Darwin accepted in CMake with GNU-ld-only link flags removed, and `SPDM_EMU_MEAS_XOR` to emulate tampered firmware. The accelerator emulator bridges MCTP type 5 from the lane to the responder's socket (`emulators/accelerator/spdm_bridge.py`). Identities (genuine, stolen-cert, tampered-fw, unknown, silent, pqc) are folders of test certificates made by `emulators/spdm/make-identities.sh`.
## Consequences
No extra VM cost. The responder is DMTF's reference behaviour, not any vendor's device. Four build attempts were needed (LOG); the script makes it reproducible. Post-quantum works here (libspdm 4.0) but not in the BMC image (libspdm 3.8.2): E11 is a prototype at emulator level (plan amendment 1).
## Evidence and links
LOG 2026-10-20 (B6), `test_spdm_identities.py`, `test_spdm_over_mctp_lane.py`, PATCH-FIT.md.
