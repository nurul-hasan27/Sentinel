# Block · lifecycle/rollback-check
Status: built · Features: L4 · Since: P07 · Emulated device

## In plain words
After new firmware starts, the BMC watches the device for a set time (the **health window**). Healthy the whole time: the update is **confirmed**. Hangs, fails its trust check or raises a serious error: the BMC puts the **previous firmware back by itself**, checks that this worked, and sets a hold so a person looks before the next update. Like a trial period for a new hire.

## What happens inside (step by step)
1. `sentinel-update-window` (on the BMC): every 3 s checks (a) the device answers a PLDM base command, (b) the last attestation is trusted for the expected version, (c) no new *trouble* hold appeared (`drain-recommended`, or `device-untrusted:<device>`); leak, cooling and update holds, and a person releasing a hold, are ignored. Two bad checks in a row = unhealthy.
2. Healthy for `WINDOW_S` (30 s): `update_confirmed` in the ledger.
3. Unhealthy: `Decide(firmware.rollback)`; the stored rollback package (force flag) goes through the same update agent; the gate asks `firmware.rollback`; the post unit attests the old firmware; then `update_rolled_back` and the `update-rolled-back` hold (only a named person can release it).
4. Block: reads the ledger and the device's real bank/version.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | enum | confirmed | `confirmed` or `rolled_back` |
| expect_version | string | "" | version the device must run afterwards |
| expect_hold | string | "" | hold that must be open |
| wait_s | int | 300 | time allowed |

## Requires / provides
Requires `update.started`; provides `update.settled`.

## Engineering detail
`meta-sentinel/recipes-sentinel/sentinel-lifecycle/files/sentinel-update-window`; Coordinator `Record` accepts only fixed update types; the hold comes from `Coordinator::onUpdateRecord`. Rollback is not a special command: it is an ordinary update with the previous package, so the same checks apply.

## Reused vs new code
Nothing upstream does this (checked 2026-10-22). Reused: the update path. New: the window, the rollback logic, the Coordinator records.

## How it is verified
Stories E22b (bad firmware), E23 (firmware that hangs: 3 of 3 runs).

## Known limits
Health is what the emulated device can show (answers, attests, no hold). The window length is a story variable; real fleets need far longer windows. Emulated timing only.

## History
See LOG.md.
