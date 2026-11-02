# P09 deviation work tracker (started 2026-11-02)
Plain English: one row per deviation Nurul asked to close (27–37) or audit against PLAN.md (11, 13–15, 17, 18, 22–24). Status changes only when a check has actually run; evidence path in the last column.

Status words: **todo** · **doing** · **done** (check ran and passed, evidence saved) · **failed** (check ran, did not pass) · **needs decision** (cannot be done as planned without Nurul) · **no change** (met as planned, or impossible by design, with reason).

| # | Planned (PLAN.md) | Gap today | Work | Check | Est. (my time / machine time) | Status | Evidence |
|---|---|---|---|---|---|---|---|
| 11 | I²C stall / lane faults investigated (A1) | serial lane A "no discovery traffic" in 1 of 10 runs, not investigated | timeboxed hunt, 3 attempts | 10-run series, cause or "not found" | 1 h / 3 h | **not resolved** (3 attempts) | evidence/P09/deviations/ , work-track-*.md |
| 13 | E40b power **and energy** within 5 % | energy not compared | add energy read (exporter, Redfish, model) to the check | E40b 3 runs + hardened 1 | 3 h / 1.5 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 14 | promtool + OpenMetrics validator in `make verify` | only the Python parser | wire promtool (installed); OpenMetrics Go validator needs a source download | unit tests + `make verify` | 3 h / 0.5 h | **partly** (live BMC page needs a new image) | evidence/P09/deviations/ , work-track-*.md |
| 15 | E41 time-to-traffic assertion | none | assert traffic within a limit in `fault/restore-lane` | E41/E41b 3 runs | 2 h / 1.5 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 17 | E39b: hold open throughout, no event lost | checked at takeover and after only | continuous hold poll during takeover + event-count check | E39b 3 runs (+ hardened) | 5 h / 2.5 h | **done** (default only) | evidence/P09/deviations/ , work-track-*.md |
| 18 | E42 permits verify after restart; E32b ledger shows each user | not asserted | add both assertions | E42 3 runs, E32b 3 runs | 2 h / 2 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 22 | soak: restart only when injected | every cycle restarts the BMC (ADR 0050) | new soak with injected restarts only (also covers 30) | 24 h soak on the Mac | 3 h / 24 h | no change (Nurul) | evidence/P09/deviations/ , work-track-*.md |
| 23 | footprint default **and** hardened, RAM and CPU at idle | default RAM only; no CPU; no stock comparison | measure hardened RAM, idle CPU both; stock image build for the size delta | measured file + block test | 2 h / 3 h + VM 1.5 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 24 | every CVSS 7+ advisory has a status | met (71/71); SBOM default-vs-hardened not confirmed | SBOM per variant from the s19 builds | diff of the two SBOMs | 1 h / VM 0.5 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 27 | block `observe/footprint`, buildhistory sizes | hand-written footprint.json | block + buildhistory on the VM, raw files saved | block unit test + one run | 4 h / VM 1 h | **partly** (block not used in a story) | evidence/P09/deviations/ , work-track-*.md |
| 28 | flagships: witness step; takeover; rack day with three BMCs | witness missing; no takeover; two BMCs | add the three parts | each flagship 3 runs | 1.5 d / 6 h | **done** (two BMCs) | evidence/P09/deviations/ , work-track-*.md |
| 29 | console replay of the new flagships | no fixtures/tests | fixtures from saved bundles + fast tests | Playwright fast | 2 h / 0.2 h | **done** | evidence/P09/deviations/ , work-track-*.md |
| 30 | soak: journal cap and fd judged | recorded, not asserted | assertions in the recorder (+ unit tests) | unit tests; real check comes with 22 | 2 h / – | **done** (code + re-score) | evidence/P09/deviations/ , work-track-*.md |
| 31 | VEX: Yocto `vex.bbclass` first; results in docs/security/ | not used; results in evidence/ | enable vex.bbclass in a build, compare, publish to docs/security/ | build + compare file | 3 h / VM 1 h | **partly** (glibc difference open) | evidence/P09/deviations/ , work-track-*.md |
| 32 | live Playwright for the new screens; Compare with two E39b runs | not done | live tests per new screen; Compare from saved E39b pair | Playwright live + fast | 3 h / 1.5 h | **partly** (6 screens live) | evidence/P09/deviations/ , work-track-*.md |
| 33 | every test number resolves to a saved file | numbers only in VERIFY.md | save raw logs of every suite run under evidence/ and link them | link-check script | 2 h / 1 h | **partly** (old numbers have no log) | evidence/P09/deviations/ , work-track-*.md |
| 34 | remove lrzsz | — | — | manifests + 4 stories on s19 | – | **done** (2026-11-01) | evidence/P09/lrzsz |
| 35 | kit reuses openbmc-test-automation `test_ac_cycles` / `lib/pdu` | own off/on commands (ADR 0052) | reuse as planned (Robot Framework stack) | dry run on the emulator | 6 h / 1 h | no change (Nurul) | evidence/P09/deviations/ , work-track-*.md |
| 36 | kit tells hardware from emulator | impossible from inside the BMC (finding) | none possible; keep refusal rules | – | – | **closed** (impossible by design) | evidence/P09/deviations/ , work-track-*.md |
| 37 | kit steps run end to end on the emulator | COMPARED path and Redfish validator not exercised | run power-diff on the power-model story; install DMTF Redfish-Service-Validator | kit dry run, all 5 paths | 3 h / 1 h | **done** (validator FAIL is real) | evidence/P09/deviations/ , work-track-*.md |

Totals (estimate): about 7–8 working days of my time; about 2 days of Mac bench time (one emulated bench at a time is the bottleneck) plus a 24 h soak if item 22 is approved; VM about 5 h ≈ $1.

Decisions 2026-11-02 (Nurul): 14/37 downloads yes; 22 no new soak; 28 two BMCs; 35 own commands; 36 closed as impossible by design.
Tracks: A = code only (worktree) 14, 29, 30, 33, 32-fast; B = VM 23, 24, 27, 31; C = Mac bench 11, 13, 15, 17, 18, 28, 37, 32-live.

Updated 2026-11-02 after the three tracks and the review fixes; see DEVIATIONS.md (update 2026-11-02) for details.
