# ADR 0050 · How the soak (planned 24 h, ran 21.9 h) runs and is judged
Date: 2026-10-31 · Phase: P09 · Status: accepted (prototype, emulated)

## Context
Plan B4 asks for a 24 h soak of update, rollback and quarantine cycles with memory, file-handle and log growth checked. The emulated BMC runs on the Mac, not on the VM.

## Decision
- `bench/soak.py` runs segments of cycles (good update, then a bad one every few cycles). Each cycle unplugs the device and restarts the BMC gracefully, because the BMC keeps what it learned about a lane until it restarts. Good cycles alternate 1.0.0 and 1.1.0 with `force: down`, because the BMC remembers the device's version.
- `observe/soak-record` samples every interval over SSH. Growth is judged per boot (boots of at least `min_hours_for_growth`, at least 6 samples) and across boots (3 or more). `dropbear@` units are left out because the recorder's own logins create them.
- The 5 % growth limit was set before the run and is not changed after it.

## Alternatives
- One BMC session for all cycles: fails on the second attach (see LOG).
- Judge whole-run growth: meaningless when every cycle restarts the BMC.

## Consequences
Result: 120 of 120 cycles pass; the growth check fails (evidence/P09/soak/summary.json). The Coordinator grows across boots, flat in the long idle boot; the cause is attributed to the in-memory ledger from the code, not proven from ledger counts. journald growth is mixed with the recorder's own logins.
