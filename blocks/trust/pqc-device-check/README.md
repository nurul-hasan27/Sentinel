# Block · trust/pqc-device-check
Status: prototype · Features: T7 · Since: P04 · Emulated, not real hardware · Test certificates only

## In plain words
Tests a device that signs with post-quantum cryptography (ML-DSA-65) against DMTF's own reference verifier. It shows the device side and the library are ready; it does **not** go through the BMC, because the BMC's SPDM daemon cannot do post-quantum yet. Like testing a new badge type on the manufacturer's reader before the building's reader supports it.

## What happens inside (step by step)
1. Start DMTF's responder with the `pqc` test identity (`--ver 1.4 --pqc_asym ML_DSA_65`).
2. Run DMTF's requester once against it; it does the full conversation.
3. Report the negotiated algorithm and whether the challenge signature verified.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| identity | pqc | pqc | the only identity this block understands |

## Requires / provides
Requires nothing (runs on the Mac); provides `pqc.checked`.

## Engineering detail
`emulators/spdm/identities.py` (`probe`). libspdm 4.0.0-rc3 with OpenSSL 3.5.9 built by `bench/build-spdm-emu.sh`.

## Reused vs new code
Reuses DMTF spdm-emu and libspdm sample ML-DSA certificates. Nothing new except the check.

## How it is verified
`test_spdm_identities.py::test_post_quantum_device_signs_with_ml_dsa`; story E11.

## Known limits
Prototype by plan amendment 1: the image's spdmd (libspdm 3.8.2, no ML-DSA) is not involved. Spdmd-level PQC needs upstream changes 95216, 93245, 92689 and 85916 to merge (backlog).

## History
See docs/phases/P04-trust/LOG.md.
