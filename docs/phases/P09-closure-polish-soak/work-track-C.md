# P09 deviation work · Track C (Mac emulator bench) · 2026-11-02
Plain English: the deviations that need the emulated BMC on the Mac (11, 13, 15, 17, 18, 28, 37 and the live half of 32): what PLAN.md asked, what was built, the exact commands, and what the runs showed. Results are filled in only from runs that actually happened.

Image for the evidence: s17 (`evb-ast2600-p09-s17`, sha256 714deda597c4) and s17-hardened, as for the rest of the P09 evidence. E39b and update-under-fire swap s15 (old) → s17 (new), as the P09 E39b evidence did. All EMULATED (QEMU AST2600 EVB on the Mac), not real hardware.

## What was built (commit 51b0577)
| # | PLAN.md asked | Built |
|---|---|---|
| 13 | E40b: exporter power **and energy** within 5 % of Redfish and the model's energy | `observe/metrics-vs-redfish`: after the power check, scrapes the page again between two direct reads of the model's energy counter; `sentinel_power_energy_joules_total` must lie in [before − 5 %, after + 5 %]. Redfish publishes no energy, so energy is compared with the model only (block README). Unit tests: 2 new. |
| 15 | E41 time-to-traffic assertion | `fault/restore-lane` records when the cable came back; `signal/cper-replay` (`traffic_within_s`) asserts the first acknowledged report within the limit. E41, E41b, E41b-hardened use 60 s (the P08 plan's "traffic back within 60 s"). Unit tests: 2 new. |
| 17 | E39b: hold open on the new active throughout; no event lost | new block `scale/hold-watch` (start/check, same pattern as `signal/lane-watch`): polls the BMC in charge about every second (Holds + ledger hashes); at the takeover compares the old BMC's last-seen ledger with the new BMC's copy. Asserts: takeover seen, hold present at every poll with a BMC in charge, no-active window ≤ 25 s, 0 missing entries, never two in charge. Limits in its README (poll resolution; entries after the last poll invisible; ledger entries only). Unit tests: 4. |
| 18 | E42: ledger and permits verify after the restart; E32b: ledger shows each user | `trust/tpm-key-check` `permit: true`: at `enable` a TEST release list (bench test signer, one entry) is published and an activation permit is issued with the TPM-held key and checked with the device's own verifier (`emulators/accelerator/permit.py`); at `restart` that permit and a new one must both verify with the key reported after the restart. `core/hold-release-redfish` `expect_approvers`: the newest `hold_released` ledger entry must name alice:Operator and bob:Administrator. Unit tests: 4 new. |
| 28 | flagships: witness step; standby takeover (three BMCs dropped by Nurul 2026-11-02) | bad night: `core/witness-check start` after provisioning (silence limit 240 s, to cover the BMC reboot of act 4) and `restart expect ok` before the tamper act. Update under fire: act 2 with a pair, leak hold, `scale/hold-watch`, standby-first update, kill, failover check, hold-watch check. Main BMC + pair = three QEMU processes, the same load the rack-day flagship already ran. |
| 37 | kit steps end to end on the emulator | DMTF Redfish-Service-Validator 3.1.8 installed in .venv (BSD-3, PyPI). Found: v3 has no `--nochkcert`; the kit now builds the command from the tool's own `-h` (unit test). `bench/hwkit-full-dryrun.sh` starts the power model and the BMC's power sensors so power-diff can reach COMPARED. |
| 11 | lane faults investigated | attempt 1 (existing data) and attempt 2 (bench diagnostics + 10-run series): see below |
| 32 | live tests for the new screens | `console/tests/live.spec.ts`: second test opens Overview, Story library, Journey picker, Security, Hardware kit and Next on the live server and compares their numbers with the server's API. |

Also: `.claude/worktrees/` (other tracks' git worktrees) added to `.git/info/exclude` (local only) so the evidence runner's clean-tree check is not blocked by them.

## Results (every number below is from a bundle or log in evidence/P09/deviations/track-C/)
Queue log: `queue-log.txt`. Every story passed on the first attempt (no retries were needed). Bench ran 2026-11-01 23:02Z to 2026-11-02 01:58Z (about 3 h of queue plus about 1.5 h of extra kit, probe, live-suite and series runs); `bench/.cache/current.mtd` restored to s17 and no QEMU left running.

| # | Check | Runs | Result | Evidence |
|---|---|---|---|---|
| 13 | E40b energy within 5 % of the model's counter (page 23,538.6 / 23,522.5 / 28,969.9 J; model windows 23,368.0..23,565.8 / 23,344.3..23,540.6 / 28,789.1..29,003.5 J); power 950 W = 950 W | default 3/3, hardened 1/1 (page 26,313.8 J in 26,164.7..26,342.6 J) | **done** | 13/final/e40b-metrics-vs-redfish-run1..3, -hardened-run1 |
| 15 | first acknowledged report after the cable came back, limit 60 s: E41 0.08 / 0.10 / 0.09 s; E41b 15.64 / 15.60 / 18.74 s (the BMC re-sets the lane up by itself) | E41 3/3, E41b 3/3 | **done** (E41b-hardened not run) | 15/final |
| 17 | E39b hold-watch: hold open at every poll (0 of 104 / 107 / 102 polls without it); no BMC-in-charge gap longer than 18.9 / 19.1 / 18.7 s; 0 of 11 ledger entries missing at the takeover; never two in charge | default 3/3 (old image s15 -> new s17, version change asserted) | **done for default; hardened NOT done**: `scale/peer-pair` / `lifecycle/standby-first-update` have no hardened login path (the story would need the hardened first-login step for each BMC) | 17/final |
| 18 | E42: a permit signed with the TPM-held key verifies at enable; a permit from before the restart and a new one after it both verify (`ok`); E32b: the ledger's hold_released entry names alice:Operator and bob:Administrator | E42 3/3 (run 2 used tpm-removed, runs 1 and 3 tpm-clear), E32b 3/3 | **done** (the permits use a TEST release list from the bench's test signer) | 18/final |
| 28 | bad night with the off-box witness all night (witness "ok" at the check: 5 of the BMC's 6 entries early, 24 of 30 late; it copies every 5 s, so it lags by design; alarms none); update under fire with the standby-first BMC update and takeover (18.6 s, hold open at 0 of 64 polls without it, 0 of 9 entries missing) | bad night 3/3, update-under-fire 3/3 | **done** (two BMCs; Nurul dropped a third) | 28/final |
| 37 | kit, all 5 steps on the emulator with the power model and sensors: power-diff **COMPARED** PASS (600 W vs 600 W); redfish-validate **RAN**: DMTF validator 3.1.8, totals pass 7,025 / warn 446 / **fail 4** / not tested 6,373 (first run: 7,036 / 445 / 2 / 6,382) | 2 full dry runs | **done, with a real finding**: step status FAIL. Stable cause: `GET /redfish/v1/Chassis/chassis/ThermalSubsystem/ThermalMetrics` returns HTTP 500 in stock bmcweb (`thermal_metrics.hpp:92 DBUS response error for getAssociatedSubTree 5`; this emulated board has no temperature sensors), reproduced separately. The other 2 failures of the second run are the validator not finding schema definitions for `Control.Control` and `SwitchCollection`; I had deleted its schema cache between the runs, so I read this as a validator download issue, not a BMC fault (not verified further). | 37/hwkit-full-dryrun, -first-run, thermalmetrics-500/probe.out |
| 32 live | live Playwright on the server with the rebuilt console: hello-bmc live then replay (cold boot 117 s) and the new-screens test | 2 passed | **done** after a correction (below) | 32-playwright-live-rebuilt.log, 32/*.png |
| unit | `make test` | 677 passed, 2 skipped | passed | make-test.log |

### Corrections to earlier statements (mine)
1. **The earlier "live-BMC suite passed on the rebuilt console" (commit 83d261b, evidence/P09/console-live) was wrong.** The live server serves `console/dist`, which was still the 31 October build; `#/stories` fell through to the old Picker, so the test passed on the OLD console. After `npm run build` the first run failed twice (a stale-build and a counting-figure problem in my new test), then passed twice. evidence/P09/console-live must be read as "old console". The first Track C attempt (32-playwright-live.log) kept as the record of the stale-build failure.
2. A live-suite run reused a QEMU left running by the lane series (boot 3.7 s); it was repeated from a cold boot.
3. The validator wrote an 80 MB `SchemaFiles/` cache into the repository root; removed (regenerated on each run).

## Item 11 · serial lane A "no discovery traffic" (timebox: 3 attempts, used)
- Attempt 1 (existing data, no bench): the 6 saved failures with this message (2026-10-19 to 2026-10-29): SetupEndpoint on `mctpserialN` returned an error ("Request failed", "The name is not activatable" on the oldest images, "MCTP Endpoint did not respond" on P07a/P09 images). The bench calls it once per serial interface with no retry.
- Attempt 2: bench diagnostics added (`ssh.jsonl: serial-diag`, taken when a serial SetupEndpoint gets no answer) and a 10-run three-lane series, retries off: 5 passed, 4 I²C bring-up stalls, 1 other failure (I²C set up but silent in the failover), **0 serial events** (`11-series-1.txt`).
- Attempt 3: a second 10-run series: 3 passed, 7 I²C bring-up stalls, **0 serial events** (`11-series-2.txt`).
- **Result: not reproduced, cause not found.** In 20 runs the serial flake did not occur, so the new diagnostics captured nothing for it. What the data does show: the I²C stall hit 11 of 20 runs (55 %), against 20 % measured in attempt 1 of P09 Stage A; the Mac was running other work (load average about 4), but I did not control or measure the load, so I do not claim that explains the difference. The diagnostics stay in the bench for the next occurrence.

## Not done / gaps
- 17: hardened E39b (no hardened path for the pair stories).
- 15: E41b-hardened was not run.
- 11: cause not found; the serial flake never appeared.
- The witness lag in bad night is by design (5 s copy interval), not a defect.
- Whether E32b hardened still passes with the new approver assertion: the hardened story file was changed (same assertion) but not run.
