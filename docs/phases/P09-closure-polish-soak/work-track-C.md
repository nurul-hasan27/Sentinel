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

## Item 11 · serial lane A "no discovery traffic"
Attempt 1 (existing runs, no bench time): every saved failure with this message (6 runs, 2026-10-19 … 2026-10-29) shows `SetupEndpoint mctpserialN` returning an error ("Request failed", "The name is not activatable" on the oldest images, "MCTP Endpoint did not respond" on P07a/P09 images), and the device counted no frame on the serial lanes. In the three P07a/P09 cases I²C and USB had been set up first and both serial interfaces failed together. The bench calls SetupEndpoint once per serial interface with no retry and reads the device counters immediately.
Attempt 2: bench diagnostics at that moment (`ssh.jsonl: serial-diag`: interface TX/RX counters, UART state, ldattach, kernel and mctpd messages, device frame counts 3 s later), then a 10-run three-lane series, retries off. Result: (pending)
Attempt 3: (pending)

## Runs
(filled from evidence/P09/deviations/track-C/queue-log.txt)
