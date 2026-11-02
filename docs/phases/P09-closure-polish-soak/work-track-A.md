# P09 deviation work · Track A record (code only; worktree branch `worktree-agent-af914d78be75ef10c`, 2026-11-02)
Plain English: what was planned for deviations 14, 29, 30, 33 and 32 (fast half), what was built, and the real results. Raw logs are under `evidence/P09/deviations/track-A/`. No emulator or VM was used. Shared docs (LOG, DEVIATIONS, VERIFY, tracker, STATUS, PLAN) were NOT edited; the parent merges the status.

## 14 · promtool and an OpenMetrics validator in `make verify` — **done**
- Plan (PLAN.md, monitoring row): "promtool, OpenMetrics validator and prometheus_client accept the page" in `make verify`.
- Built: `orchestrator/sentinel/metrics_validate.py` (three checkers), `bench/metrics-pages.sh` (renders real pages with the real exporter from saved evidence ledgers), `bench/check-metrics-pages.py`, `bench/build-om-validator.sh` (downloads prometheus/OpenMetrics at commit b299efb0524d, Apache-2.0, builds with Go), `make metrics-validate` (called by `make verify`), a `validators` parameter in `observe/metrics-check`, README, clean-room and reuse-register rows.
- **Finding and fix:** the OpenMetrics validator refused 2 of 4 real pages: the exporter wrote `# TYPE`/`# HELP` for a family with no samples (e.g. `sentinel_hold_open` when no hold is open) followed by another family. The spec (OpenMetrics.md line 142) allows an empty family, the Go validator does not. Exporter changed: no empty families; `sentinel_decisions` always lists allow/defer/deny.
- promtool note: its default lint says "no help text" for every OpenMetrics counter (HELP is on the family name); the verdict uses `--extended --lint=none` (parse), lint notes are recorded, not failed. promtool 3.15.1.
- Results (real runs): `14-metrics-pages.log` and `14-make-metrics-validate.log`: all 4 pages (bad-night, e42-clear, e32b, update-under-fire ledgers) accepted by all three; a broken copy refused by all three. `14-exporter-tests.log`: 7 C++ exporter tests passed (6 old + 1 new). `14-block-tests.log`: 10 block tests passed. Pages in `evidence/P09/deviations/track-A/metrics-pages/`.
- Not done: the **live BMC** page was not re-checked with the OpenMetrics validator (needs the image with the exporter fix: a new image build, parent/VM track); `validators` default is therefore `[prometheus_client, promtool]`, `openmetrics` is opt-in until then. Commit `7cf6cab`.

## 29 · console replay of the new flagships — **done**
- Fixtures copied from `evidence/P09/final` into `console/tests/fixture-runs/` (bad-night run1, update-under-fire run1, rack-day run1, E39b run2). 3 new fast Playwright tests check key hops (cut cable, REJECTED, grade 2, hold, DEFER before ALLOW, TRUSTED, ledger verified/tamper found, surge, takeover 17.9 s, hold kept).
- Bug found by the new fixtures and fixed: Peer, Blind and Rack dropped result events the restart/pair blocks record under the `orchestrator` probe, so numbers showed as dashes; they now leave out only runner bookkeeping.
- Results: `29-32-fast-suite-full.log`: **30 passed** (26 old + 4 new) against this worktree's UI and server; `29-32-fast-new-tests.log` (an earlier partial run, kept: it shows the failures before the fix).

## 32 (fast half) · Compare of two saved E39b runs — **done**; live half is not mine
- New "Saved runs side by side" table on the Peer screen (`peer-runs-compare`), numbers parsed from each run's own trace; a 4th new fast test checks 2 rows (17.8 s / 18.0 s takeover, 89.6 s). Live Playwright tests for the new screens were not part of Track A.
- Static suite on the rebuilt replay build: `29-32-static-suite.log` **10 passed**. Commit `50817c2`.

## 30 · soak recorder: journal cap and file handles — **done (code and re-score); no new soak run**
- Built in `observe/soak-record`: reads the journald cap from the BMC at stop (`RuntimeMaxUse`, else `SystemMaxUse`; param `journal_cap`), asserts the journal stayed under it (no cap found = "not judged, so not passed"); open file handles per program may not climb more than `FD_SLACK = 5` inside a judged boot or from first to last boot. PLAN.md gives no handle number; 5 is our choice and is documented in the README.
- The cap value comes from the P06 default rootfs export (`RuntimeMaxUse=64M`), **not from s17** (not re-read; s17 differs from P06 by newer packages only, but this is not proven).
- Tests: `30-soak-record-tests.log` 12 passed (incl. a test on the saved soak). Re-score of the saved 22 h soak, read-only, `30-saved-soak-rescore.log`: journal max 20.5 MB under 64 MiB; worst handle rise 4 inside a boot (rsyslog), 1 across boots; its recorded verdict (growth FAILED) is unchanged. Commit `cd1c052`.

## 33 · test numbers resolve to saved logs — **done for the checker and for today's suites; 7 historical numbers stay unresolved**
- Built `bench/check-test-claims.py` (every "N passed" in a doc must appear in a saved raw log under evidence/; `--list`), tests `orchestrator/tests/test_check_test_claims.py` (4 passed).
- Saved raw logs of today's runs: `33-make-test.log` (**674 passed, 2 skipped**), `33-cpp-test.log` (**156 passed**), `33-shield.log` (**7 passed**), `33-demo-static-build.log`, fast and static console suites (above).
- Checker on VERIFY.md, REPORT-B/C, FINAL-REPORT (`33-claims-check.log`): 7 and 156 resolve (to today's reruns, same numbers); **634, 646, 655 (unit tests) and 25, 27 (console) do NOT resolve**: no raw log of those original runs exists, and I did not re-create them. The docs that quote them are shared files I did not edit; the parent should either mark them "log not saved" or cite today's 674/30/10 numbers.
- Environment note: this worktree needed the gitignored `bench/.cache` files linked from the main checkout and `make cpp-build` before `make test` gave 2 skips (first attempts showed 9 failures, then 33 skips, from missing cache files; not code problems). Not committed (cache is ignored).

## Commits (worktree branch)
7cf6cab (14) · cd1c052 (30) · 50817c2 (29, 32 fast) · item 33 commit and this record: see `git log`.
