# Block · trust/attach-device
Status: built · Features: T1, T2 · Since: P04 · Emulated, not real hardware · Test certificates only

## In plain words
Plugs one or two pretend devices into the BMC, each answering the identity questions in its own way: **genuine**, **stolen-cert** (a copied certificate chain, but not the secret key), **tampered-fw** (right identity, changed firmware measurements), **unknown** (a maker the BMC was never told about) or **silent** (never answers). Like visitors at a secure building: a real badge, a photocopied badge, a real badge with a changed uniform.

## What happens inside (step by step)
1. `spdm_responder_emu` starts in the identity's folder (`emulators/spdm/make-identities.sh` made them).
2. The accelerator emulator attaches to the lane and answers MCTP type 5 by passing SPDM messages to the responder (`spdm_bridge.py`).
3. The BMC's mctpd sets up the endpoint; spdmd notices a device that supports SPDM and starts: GET_VERSION, capabilities, algorithms, digests, **GET_CERTIFICATE** (checked against the provisioned trust anchor), **CHALLENGE** (fresh nonce signed), **GET_MEASUREMENTS**.
4. The wire probe shows each SPDM step with the real bytes; the block waits until the first request is seen.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| identity | enum | genuine | how the first device behaves |
| second_identity | enum | none | optional second device on the other lane (for T2) |
| lane / second_lane | enum | serial-a / serial-b | where they plug in |
| firmware | string | "" | P07: e.g. `"1.0.0"` gives the first device two firmware banks and the PLDM firmware-update role (type 5); the pretend SPDM side then measures what the running firmware makes it measure |
| firmware_xfer | int | 0 | P07: transfer size in bytes the device asks for per data request (0 = as large as the update agent allows; 64 makes the transfer take many round trips, like a slow link) |
| firmware_dark_s | number | 3.0 | how long the device is silent while it restarts after an activation or reset (emulated) |
| wait_s | int | 90 | time allowed for the BMC to start asking |
| expect_asks | yes / no / first_only | yes | `no` = a BMC that never asks (the unfixed build); `first_only` = only the first device is ever asked (the build without the bind fix) |

## Requires / provides
Requires `bmc.running`; provides `device.attached`.

## Engineering detail
`bench.start_spdm_device`, `bench.bring_up_lanes`; SPDM steps decoded in `bench._wire_tap` (`SPDM_NAMES`). The verdict itself is made inside the BMC (spdmd + Coordinator), never by this block.

## Reused vs new code
DMTF spdm-emu and libspdm sample certificates reused; two small patches (`patches/spdm-emu/`): macOS build, and `SPDM_EMU_MEAS_XOR` to emulate tampered firmware. New: identities, bridge.

## How it is verified
`test_spdm_identities.py` (each identity behaves as designed against DMTF's requester), `test_spdm_over_mctp_lane.py` (full flow through our MCTP framing); live stories E06–E11.

## Known limits
Test certificates from the libspdm sample generator. The responder is DMTF's reference code, not a model of any vendor's device. Post-quantum signatures are NOT exercised through this block: spdmd on the image cannot do ML-DSA (see `trust/pqc-device-check`, a prototype).

## History
See docs/phases/P04-trust/LOG.md.
