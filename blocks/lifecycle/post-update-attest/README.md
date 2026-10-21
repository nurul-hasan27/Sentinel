# Block · lifecycle/post-update-attest
Status: built · Features: L5 · Since: P07 · Emulated device, test keys

## In plain words
After the device restarts on new firmware, the BMC must not just take its word for it. It starts a **fresh trust session** (a restarted device cannot continue the old one) and compares what the device now measures with the **signed known-good values for the version we meant to install**. This block reads the verdict. Like a new employee showing their ID on day one in the new uniform: the guard checks it against the list for the new role.

## What happens inside (step by step)
1. `sentinel-update-attest` (PostUpdateTarget): waits until the device answers, then `ForgetAttestation`, restarts `spdmd` (new VCA/CHALLENGE session), waits for the Coordinator's fresh verdict.
2. Coordinator: fetches signed measurements, compares with every signed set (`refvals.json` = 1.0.0, `refvals.d/*.json`), records `attestation_received` (with the matched version) and the verdict (`trusted` or `quarantine` + hold).
3. The unit fails the update if the verdict is not `trusted` for the expected version; pldmd then reports the update as failed and the window starts a rollback.
4. Block: reads those ledger entries.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | enum | trusted | `trusted`, `quarantine`, `any` |
| expect_version | string | "" | the known-good version the measurements must match |
| wait_s | int | 150 | time allowed |

## Requires / provides
Requires `update.started`; provides `update.attested`.

## Engineering detail
Known-good sets are signed bundles (Ed25519, provisioning key) compiled from CoRIMs by `orchestrator/sentinel/lifecycle/refvals.py`; the pretend SPDM device measures according to the running firmware's `meas_xor`. Mixed blocks from two versions never match.

## Reused vs new code
Reused: spdmd, Coordinator attestation rules (P04). New: multi-version sets, post-update unit, fresh-session step.

## How it is verified
Unit tests in `daemons/sentinel-coordinator/test/update_test.cpp`; stories E20b, E22b (bad firmware is quarantined and rolled back).

## Known limits
Restarting `spdmd` re-attests every SPDM device on the BMC; per-device re-negotiation is not available in the daemon at our pin.

## History
See LOG.md.
