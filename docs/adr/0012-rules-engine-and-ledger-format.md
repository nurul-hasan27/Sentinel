# ADR 0012 · JSON rules for the Safety Coordinator; hash-chained ledger with signed checkpoints
Date: 2026-10-20 · Phase: P03 · Status: accepted

## Context
The Coordinator must be explainable to a non-programmer and its evidence must be checkable by someone who does not trust the BMC code.
## Decision
- Rules: a JSON file, first match wins, outcomes allow/defer/deny, holds released only by a named person, fail-closed on unreadable rules (an unreadable file denies everything); the shipped rules end with an explicit `default-allow`, so unknown actions are allowed. Checkpoints are made on demand (Checkpoint call), not every N entries.
- Ledger: JSON Lines, canonical JSON per entry, `hash = SHA256(0x00 ‖ canonical entry JSON incl. prev_hash)`; Merkle leaf hash per RFC 9162 (`SHA256(0x00‖entry)`); checkpoints as C2SP signed notes with Ed25519 (OpenSSL).
- Verifier: separate Python program (`cryptography`), so a bug in the C++ writer cannot hide itself.
## Consequences
Plain files, no database, easy to copy off the BMC. Format is ours (rules) but uses public standards (hashing, signed notes). Rules are not a policy language: no variables or loops, by design.
## Evidence and links
daemons/sentinel-coordinator, orchestrator/sentinel/ledger_verify.py, 10 cross-language tamper tests, E05, E27.
