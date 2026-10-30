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
