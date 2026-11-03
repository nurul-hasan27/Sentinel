# P07h VERIFY (R3 part 1)
| Check | Command | Real result |
|---|---|---|
| Series applies at its parent | git am -3 of 96364-96367 on dfb79e8 | all 4 applied (evidence/P07h/R3-A12/apply-attempts.md); on 71b1b2b it fails |
| Image builds | bench/rebuild-and-fetch.sh evb-ast2600-p07h-s20 | build 3 ok (builds 1-2 failed, see LOG) |
| A1 control | E20b x5, E20 x5 on s17 | 10/10 passed; evidence/P07h-A1/SUMMARY.md |
| A12 | E20c x5 s20, x3 s19; E20b x3, E20 x3 s20 | 14/14 passed; GetStatus after activation 5/5 (s20) vs 0/3 (s19); evidence/P07h-A12 |
| Unit tests | make test | first run 6 failed (block default), after fix 696 passed / 2 skipped; logs in evidence/P07h-A12/ |
| Not run | A2, A3, series failure case | – |

## R3 part 2 (2026-11-03)
| Check | Real result |
|---|---|
| E20d x3 old pin s19 | 3/3 assertion "failed" not met (old pldmd reports activated); evidence/P07h-A12/final/e20d-*-s19-* |
| E20d x3 series s20 | 3/3 assertion not met (no ledger failure; pldmd log shows timeout); evidence .../e20d-*-s20-* |
| E20d x3 series + watcher rule s21 | 3/3 pass; ledger update_failed recorded; .../e20d-*-s21-* |
| E20e x3 s20, x3 s19 | 6/6 pass; GetStatus answered +8.7 to +8.8 s on s20, none on s19 |
| E20c x1 s21 | pass |
| make test | 696 passed / 2 skipped (evidence/P07h-A12/make-test-r3-final.log) |
Images: s20 9a102a5abe99, s21 50154fca6de2 (default only; no hardened run).

## R4 and close (2026-11-03)
Commands and real results:
- `cd console && npx tsc --noEmit` → exit 0
- `cd console && npx vite build` → built; `npx playwright test` → 32 passed (3.4 min; includes the 2 live specs)
- `make test` (R3 final) → 696 passed, 2 skipped (evidence/P07h-A12/make-test-r3-final.log)
- Independent verifier (subagent): recomputed A1/A12 medians and worst cases from trace.jsonl, GetStatus times from serial-a.pcap (E20c s20 +6.13 to +6.47 s, median 6.32; E20e s20 +8.69 to +8.81 s; s19 none), E37/E38/E39b numbers: all match. Saved Gerrit patches vs our exported 0001-0004: identical trees (checked with git).
Acceptance (PLAN §6), said plainly:
| Criterion | Status |
|---|---|
| Coverage (every approach has a verdict) | met |
| Sources | met |
| Novelty (honest, no new mechanism claimed) | met |
| Measurement (5 runs, three planes, same method) | **partly met**: several sets have 3 runs; device plane only with the common method |
| Controls (negative control + failure case ending in a correct rollback) | **partly met**: control and failure case exist for A12; rollback after the failure was not exercised; A3 has no failure case |
| Honesty | met |
| Reproducible (run bundles; a "dark time compare" story) | **partly met**: run bundles and commands saved; the compare story was not built |
| Docs | met after fixes (registers, devlog, 05, REPORT) |
