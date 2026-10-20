# Block · fault/ledger-tamper
Status: built · Features: C3 · Since: P03 · Emulated, not real hardware

## In plain words
Quietly change the BMC's stored evidence file, as an intruder might. Like someone altering one page of the guard's logbook.

## What happens inside (step by step)
1. Read the entry count over SSH.
2. Edit/delete/truncate with BusyBox `sed`/`head`.
3. Emit a failing-status trace event so the audience sees the damage; the daemon is not told.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| mode | enum | edit_entry | edit_entry, delete_entry or truncate |
| index | int | 1 | entry to affect |

## Requires / provides
Requires `ledger.verified`; provides `ledger.tampered`.

## Engineering detail
Code: `blocks/fault/ledger-tamper/block.py`, bench helpers in `orchestrator/sentinel/bench.py` (`ssh_event`, `coord_call`, `ledger_lines`). Coordinator D-Bus: `xyz.openbmc_project.Sentinel.Coordinator1`.

## Reused vs new code
New (a test fault).

## How it is verified
E27 story; the following ledger-verify must fail and name the entry.

## Known limits
Dev only (uses SSH root on the emulated BMC). Only edit_entry has been run live so far.

## History
See `docs/phases/P03-error-intelligence/LOG.md`.
