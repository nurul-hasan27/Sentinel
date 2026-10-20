# Block · core/ledger-verify
Status: built · Features: C3 · Since: P03 · Emulated, not real hardware

## In plain words
Check the evidence ledger has not been tampered with, using a separate program. Like an auditor re-adding the whole ledger with their own calculator and comparing with the clerk's signed totals.

## What happens inside (step by step)
1. Ask the Coordinator for a signed checkpoint (`Checkpoint`).
2. Copy `/var/lib/sentinel/ledger.jsonl` and the public key to the laptop.
3. `ledger_verify.verify` checks index continuity, prev_hash links, entry hashes, RFC 9162 Merkle root against every signed checkpoint.
4. First good check pins a witness in the run folder; later checks compare against it.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | ok/broken | ok | what the story expects |
| expect_index | int | -1 | exact entry that must be named |
| checkpoint | bool | true | create a fresh checkpoint first |

## Requires / provides
Requires `coordinator.decided`; provides `ledger.verified`.

## Engineering detail
Code: `blocks/core/ledger-verify/block.py`, bench helpers in `orchestrator/sentinel/bench.py` (`ssh_event`, `coord_call`, `ledger_lines`). Coordinator D-Bus: `xyz.openbmc_project.Sentinel.Coordinator1`.

## Reused vs new code
RFC 9162 hashing, C2SP signed-note, `cryptography` Ed25519. New: verifier in Python, independent of the C++ writer.

## How it is verified
10 cross-language tamper tests (`test_ledger_verify.py`); E27 live: edit of entry 1 named as entry 1.

## Known limits
Software key, no hardware root of trust. Cutting the tail after the last checkpoint is undetectable without the laptop-side witness.

## History
See `docs/phases/P03-error-intelligence/LOG.md`.
