# Block · core/coordinator-decision
Status: built (engine) · enforcement planned · Features: C2 · Since: P03 · Emulated, not real hardware

## In plain words
Ask the Safety Coordinator what it concluded about the latest error and optionally whether an action may proceed. Like asking the duty manager what they made of the alarm and whether maintenance may go ahead.

## What happens inside (step by step)
1. Poll the ledger over SSH for the Coordinator's `cper_received` → `verdict` → `hold_set` entries for the latest record.
2. Optionally `Release(hold, by)`.
3. Optionally `Decide(action)` over D-Bus (`busctl --json=short`), which itself writes a ledger entry.
4. Emit trace events (probe `ssh`) carrying `ledger_index` and `ledger_hash`.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect_recommendation | enum | "" | assert drain/watch/log-only |
| expect_hold / expect_no_hold | str / bool | | assert hold state |
| action | str | "" | action to ask about |
| expect_verdict | enum | "" | assert allow/defer/deny |
| release_hold, released_by | str | | release a hold as a person |
| wait_s | int | 20 | wait for the verdict |

## Requires / provides
Requires `cper.sent`; provides `coordinator.decided`.

## Engineering detail
Code: `blocks/core/coordinator-decision/block.py`, bench helpers in `orchestrator/sentinel/bench.py` (`ssh_event`, `coord_call`, `ledger_lines`). Coordinator D-Bus: `xyz.openbmc_project.Sentinel.Coordinator1`.

## Reused vs new code
Reuses nothing upstream (new rules engine, ADR-0012 to come). Uses busctl on the BMC.

## How it is verified
E05 story; C++ rules tests (20) and coordinator tests; live Decide returns defer while the hold is open and allow after release.

## Known limits
The Coordinator only answers; nothing in the image yet obeys it (firmware/power enforcement is P05/P07). Reads over SSH (dev only).

## History
See `docs/phases/P03-error-intelligence/LOG.md`.
