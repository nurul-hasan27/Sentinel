# P08 · VERIFY (commands and real output; all on the emulator, image `evb-ast2600-p08-s15` and `-s15-hardened`)

Every number is from a `result.json` in `evidence/P08/final/` or `evidence/P08-regression/final/`; the runner log with every pass, fail and repeat is `evidence/P08/run-log.txt`. Failed or replaced bundles are kept in `evidence/P08/superseded/` on purpose.

## Checks run on 2026-10-27/28
```
$ make test
594 passed, 2 skipped, 1 warning in 206.76s            (after adding the two missing block READMEs; the first run had 2 failures from exactly that)
$ make cpp-sanitize           # ASan + UBSan
[==========] 138 tests from 26 test suites ran.   [  PASSED  ] 138 tests.
$ make shield
7 passed in 1.27s
$ (cd console && npx playwright test fast.spec.ts)
20 passed (41.6s)           # includes the two new Rack screen tests
$ python3 bench/crosscheck-pcaps.py evidence/P08 evidence/P08-regression
TOTAL 50683 packets from 83 captures: tshark and our decoder agree on 50683; disagree on 0
PLDM headers: 22098 reassembled messages (15553 of type 5, firmware update): tshark and our decoder agree on 22098; disagree on 0
```
Image check over every kept bundle: 135 bundles, all `ok: true`; `env.json` names `evb-ast2600-p08-s15` (123) or `-s15-hardened` (12). None names an older image.

## Acceptance against PLAN.md
| Item | Result | Evidence |
|---|---|---|
| A1 E24, 3 of 3 | met in its stated limits: members listed (seen 2-4 s after the trust step in the trace, no recorded number, DEVIATIONS 17); satellite answer equals its own direct answer; a frozen satellite is reported unreachable (the client sees a dropped connection after 18 s, not the 10 s of the plan, DEVIATIONS 3); back after release; no restart-and-re-register story (DEVIATIONS 12) | final/e24-rack-aggregation-run1..3 |
| A2 E25, 3 of 3 | met: warning after 6.3-6.4 s, takeover 18.1-18.6 s (limit 20, thin margin), open hold inherited, leak answered 0.4-3.0 s after takeover | final/e25-bmc-failover-run1..3 |
| A2 E25b, 3 of 3 | met: takeover 18.4-19.2 s, old BMC stepped down in 5.9 / 1.1 / 0.7 s (limit 10), both in charge at most 0.6 s (frozen BMC only) | final/e25b-split-brain-run1..3 |
| F6 E26, 3 of 3 + cap_fail 3 of 3 | met: peak 1300 W (one run 1048.9 W), under budget again 0.3-5.4 s, cap 950 W read back, cap removed after 25 s; with cap_fail the failure is ledgered and escalated | final/e26-surge-capping-run1..3, -capfail-run1..3 |
| F5/F7 E40, 3 of 3 | met in part: 21 families accepted by the reference parser, loopback only; holds 1 = 1, ledger 15 = 15; carbon 0.0101 kWh x 125 g/kWh = 1.26 g (GB 2024, labelled estimate); power/energy not compared with Redfish (DEVIATIONS 14) | final/e40-metrics-and-carbon-run1..3 |
| Carried E41 | 6 of 6 runs, 40 of 40 reports stored; true re-discovery of a reset device not shown (DEVIATIONS 5, 15) | final/e41-lane-recovery-run1..6 |
| S8 drain advisor (stretch) | reading notes only, not run | docs/research/drain-advisor.md |
| P07a evidence set on the P08 images | all kept stories pass on s15 / s15-hardened, including E37 (host work lost), E38 3 of 3 (rack peak 55-56 C), E39 3 of 3 (back in 383-415 s), E34 3 of 3 (372-382 s), E36a-d, hardened set | final/, P08-regression/final/ |

## What failed on the way (kept, not hidden)
1. E24 run 2 and 3: the first merged list request after the satellite was released was dropped. Block now retries; E24 repeated 3 of 3 (bundles in superseded/).
2. E25b run 2: old BMC stepped down in 10.3 s against 10 s. Unchanged repeat passed 3 of 3.
3. `bad-night-in-the-rack`: 5.82 s against 5 s once; passed in the regression group (failed bundle in superseded/).
4. E25 and E25b bundles named the wrong image in `env.json` (found while preparing the review). Block fixed; the six runs repeated on s15.
5. An independent verifier review found 14 wording and evidence problems; all were fixed or entered as DEVIATIONS 11-17.
