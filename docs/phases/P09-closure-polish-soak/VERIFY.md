# P09 · VERIFY (Stage A)

Image: default `evb-ast2600-p09-s17` (sha256 714deda597c4…), hardened `evb-ast2600-p09-s17-hardened`. Emulated, not real hardware.

| Criterion | Command / story | Result | Evidence |
|---|---|---|---|
| F4 resume after BMC reboot | `bench/run-p09-evidence.sh evb-ast2600-p09-s17 stageA` (E31e x3) | 3/3 pass; hardened 1/1 | evidence/P09/final/e31e-* |
| TPM-sealed ledger key; clear and removed | E42 x3 each | 6/6 pass; hardened 2/2; keyless Coordinator keeps the chain, opens hold, makes no new key | e42-* |
| Redfish-identity hold release | E32b x3 | 3/3 pass; hardened 1/1 | e32b-* |
| Power on D-Bus = monitoring page | E40b x3 | 3/3; Redfish 950 W = monitoring 950 W; hardened 1/1 | e40b-* |
| Lane re-discovery after device reset | E41b x3 | 3/3; the BMC set the lane up again by itself after 19.3, 18.7 and 24.8 s; hardened 1/1 | e41b-* |
| Satellite restart + rack holds | E24b x3 | 3/3 (default only); restart-to-listed 89.0, 97.0, 92.9 s against 120 s (rerun after review fix) | e24b-* |
| Standby-first update | E39b x3 | 3/3 (default only; takeover about 18 s of 20 s; old -> new fingerprint none-b8390ad4 -> none-92f4b017; rerun after review fix) | e39b-* |
| I²C stall | `bench/run-lane-stall-series.sh` | cause not found; see DEVIATIONS 7 | evidence/P09/lane-stall-series-*.txt, evidence/P09/stall-bundles/ |
| Regression | `regress-a`: 11 older stories on s17 | 11/11 | evidence/P09/run-log.txt; bundles in evidence/P09-regression/final/ |
| Unit tests | `make test` | 634 passed, 2 skipped (2026-10-30) | below |
| C++ under sanitizers | `make cpp-sanitize` | 156 passed | below |
| Wire cross-check | `.venv/bin/python bench/crosscheck-pcaps.py evidence/P09` | 5,175 packets from 8 captures: agree 5,175, disagree 0; PLDM 2,985 reassembled: 0 disagree | below |

```
$ make test            -> 634 passed, 2 skipped, 1 warning in 218.20s
$ make cpp-sanitize    -> [==========] 156 tests from 29 test suites ran. [  PASSED  ] 156 tests.
$ crosscheck-pcaps.py  -> TOTAL 5175 packets from 8 captures: tshark and our decoder agree on 5175; disagree on 0
```
Rule kept: every bundle's `env.json` names the image it ran on (checked for the hardened set; E39b lists both images).

Independent review: `verifier` subagent, 2026-10-30. It confirmed 30 bundles ok with clean tree and right images, and re-ran make test (634), coordinator tests (156), wire check. It found the E24b timing bug, a weak E39b check, and missing docs; all fixed or listed in DEVIATIONS 13-19 (LOG finding 13).


---
# P09 · VERIFY (Stage B), 2026-10-31
Images: default s17 (sha256 714deda597c4…), hardened s17-hardened (e2dd866a3bf0…). Emulated, not real hardware.

| Criterion (PLAN §7) | Command / story | Result | Evidence |
|---|---|---|---|
| Flagships | 3 stories x 3 runs | 9/9 pass, clean tree | evidence/P09/final/flagship-*, bad-night-in-the-rack-* |
| Footprint | footprint.json | package sizes + idle RAM (default only); hardened RAM and CPU not measured | evidence/P09/footprint/footprint.json |
| CVE triage | bench/vex-build.py | all 71 CVSS>=7 have a status: 41 affected, 12 fixed, 16 not_affected (reason), 2 under_investigation (after review) | evidence/P09/vex/, ADR 0051 |
| Soak | bench/soak.py --hours 24 | **120/120 cycles pass; growth criterion FAILED** (see DEVIATIONS 20; planned 24 h, ran 21.93 h) | evidence/P09/soak/summary.json |
| Regression | bench/run-p09-evidence.sh | 81 regression bundles pass (73 on s17, 8 on s17-hardened; e10u not counted) and all 39 Stage A and flagship bundles pass; e10u cannot pass on a fixed image (explained) | evidence/P09-regression/final/, evidence/P09/run-log.txt |
| Wire cross-check | bench/crosscheck-pcaps.py | final regression: 99,623 packets, 0 disagree; evidence/P09: 9,136 of 9,138, the 2 are empty USB captures in failed stall bundles | below |
| Tests | make test / cpp-sanitize / shield / console | 646 passed, 2 skipped / 156 passed / 7 passed / 27 passed | below |
| Report | bench/check-report-links.py | 0 missing paths | below |
| Presenter, run --speed, composer, screens | console Playwright | included in the 27; Soak screen shows saved evidence incl. the failed check | console/tests/ |

```
$ make test            -> 646 passed, 2 skipped, 1 warning in 226.21s
$ make cpp-sanitize    -> [==========] 156 tests from 29 test suites ran. [  PASSED  ] 156 tests.
$ make shield          -> 7 passed in 1.27s
$ npx playwright test  -> 27 tests: 25 passed first run; 2 fixed (outdated 'not measured yet' test; live test needs the default image, current.mtd had been left on hardened); then fast+live 27 passed
$ crosscheck (final regression) -> TOTAL 99623 packets from 55 captures: agree 99623; disagree 0. PLDM 35222 reassembled: 0 disagree
$ crosscheck (evidence/P09)     -> TOTAL 9138 packets from 23 captures: agree 9136; disagree 2 (empty usb.pcap in two stall bundles)
$ check-report-links   -> 32 paths checked, 0 missing (final report)
```
Not run in Stage B: E24b and E39b on hardened; CPU at idle; Stage C.


---
# P09 · VERIFY (Stage C, kit dry run), 2026-10-31
Emulator only. No hardware result exists.
| Check | Command | Result | Evidence |
|---|---|---|---|
| Kit dry run | `hwkit/sentinel_hwkit.py all --dry-run ...` (README) | preflight PASS, redfish-validate SKIPPED, power-diff NOT AVAILABLE, soak PASS (OOM/restarts only), power-cycle x2 PASS | evidence/P09/hwkit-dryrun/ |
| Refusal | preflight with board/operator/serial, target 127.0.0.1 | claim refused (loopback) | evidence/P09/hwkit-refusal/ |
| Kit unit tests | `pytest hwkit/tests` | 7 passed | below |
| Tests | `make test` | 655 passed, 2 skipped (before the last 2 kit tests; they pass above) | below |
| Sanitizers | `make cpp-sanitize` | 156 passed | below |
| Console | `npx playwright test` | 27 passed | below |
Independent review: verifier subagent, 2026-10-31: kit soak/power-cycle/report issues fixed; demo Level 3 issues sent back to the demo session; see LOG.

## Deviation work 2026-11-02 (merged main; logs under evidence/P09/deviations/)
| Check | Command | Result | Log |
|---|---|---|---|
| Type check | `npx tsc --noEmit` | exit 0 | final-suites/tsc-2.log |
| Console, server fixtures | `npx playwright test tests/fast.spec.ts` | 30 passed | final-suites/playwright-fast-2.log |
| Console, replay-only build | `npx playwright test -c playwright.static.config.ts` | 10 passed | final-suites/playwright-static-2.log |
| Live console on the real bench | `npx playwright test tests/live.spec.ts` | 2 passed (after rebuilding console/dist) | track-C/32-playwright-live-rebuilt.log |
| C++ with sanitizers | `make cpp-sanitize` | rc 0; amd-decode-tests 4 passed, coordinator-tests 156 passed | review-fixes/cpp-sanitize.log |
| Python, orchestrator + hwkit | `pytest orchestrator hwkit -q -rs` | 302 passed, 2 skipped (live bench tests) | review-fixes/pytest-orch-hwkit.log |
| Python, full suite, **partial** | `pytest -q -rs --ignore=emulators/accelerator/tests/test_mctp.py` | 676 passed, 9 failed, 2 skipped: all 9 failures are `ModuleNotFoundError: bitarray`, and test_mctp.py needs `pymctp`; both packages were lost when `.venv` was rebuilt (see LOG). **The full `make test` has not been re-run since.** | final-suites/make-test-2-partial.log |
| Last full run before the rebuild | `make test` | 690 passed, 5 skipped (3 metrics-check tests need promtool and the OpenMetrics validator) | review-fixes/pytest-full-rs.log |
| Stories | via bench/run-story-evidence.sh | see DEVIATIONS update table; 12 review-fix runs passed first attempt | review-fixes/story-runs.log, track-C/queue-log.txt |

**Numbers without a saved log (do not rely on them):** 634 / 646 / 655 unit tests, 25 / 27 console tests quoted earlier in this file and in REPORT-A.md / LOG.md; the claim "C++ sanitizers 156" is now backed by review-fixes/cpp-sanitize.log. Earlier statement that the live suite passed on the rebuilt console was wrong (old build); the valid result is the 2 passed above.
Independent review 2026-11-02: verifier subagent checked every item against PLAN.md and the saved logs; its 15 findings are fixed or recorded in DEVIATIONS (update 2026-11-02).

### Full unit suite after environment restore (2026-11-02)
Command: `make test` → 696 passed, 2 skipped, exit 0. Log: evidence/P09/deviations/final-suites/make-test-full-2026-11-02.log
