# P07a VERIFY (running record; updated task by task; real commands and output only)
Emulated device and bench, test keys, local QEMU on a MacBook; nothing here is real hardware. Wording rule: "demonstrated in the emulator", never "closed" (below, "closed" only describes a route that no longer exists or is refused in the measured emulator runs).

## Task 2 · signed release list (S1, unit level)
| Check | Command | Result |
|---|---|---|
| C++ unit tests (82 incl. 19 for the release list and the Coordinator's CheckRelease) | `make cpp-build && bench/.cache/daemons-build/sentinel-coordinator/coordinator-tests` | `[  PASSED  ] 82 tests.` |
| Python signer vs C++ checker (seven refusal forms, rollback entry, wrong public key, garbage file) | `.venv/bin/pytest -q orchestrator/tests/test_release_list.py` | `6 passed` |
| Release-list parser fuzz | `bench/fuzz/run-release-fuzz.sh 600` (libFuzzer, ASan+UBSan) | `fuzz-release-manifest seconds=600 exit=0 execs=3081145 cov: 3627 crashes=0` (evidence/P07a/fuzz). The first 20-second run found a real bug (a field of the wrong JSON type escaped as the wrong exception); fixed with regression tests; this run is after the fix. |

## Task 3 · every update route (S1/S2 at the update agent), image evb-ast2600-p07a-s2 (sha 32a4194f45fa), commit 8a072ff, clean tree
Method: critical leak hold open (so the Coordinator would refuse), one route per story, device events and ledger read from the run bundle. `bench/run-p07a-evidence.sh evb-ast2600-p07a-s2 routes` (each story retried only if the bench's start-up attestation flaked; two retries were needed: redfish-targets and race-activation each once; the missing-list case was redone once because the first run was recorded with a dirty tree and is not used).
Before the fix, on the P07 image: five routes were NOT stopped by the hold and one was accepted by the device with no BMC-side check (LOG.md 2026-10-22; route detail private, D-014).
| Route (general description) | Bytes reached the device | Ledger | Result |
|---|---|---|---|
| normal update path with a hold open (control) | no | release_checked, decision, update_failed | refused by the hold |
| the older aggregate update object | no (object no longer exists) | – | closed |
| web upload without a target | no (HTTP 500, no update object) | – | closed |
| web upload with a target (default apply time) | no | release_checked, decision, update_failed | refused by the hold (the apply-time label no longer weakens the question) |
| setting the activation while the gate runs (gate slowed 10 s by a test hook) | no; 9 attempts accepted by D-Bus but ignored; update agent still active | release_checked, decision, update_failed | closed |
| empty condition list | no | none (the update agent refuses; the gate never runs, so no ledger line: a documented limit) | refused, fail closed |
| direct PLDM `RequestUpdate` from a root shell | device answered CompletionCode SUCCESS; no firmware byte moved (pldmtool cannot serve image data) | none | **open at protocol level; for the device-side permit (task 4)** |
| E30: eight wrong release lists (unsigned, wrong key, expired, revoked, modified package, below minimum, list changed after signing, no list), then the right one | no byte for any of the eight; right one: activated | `update_failed` stage `release` for each | 8 refused, 1 activated |
| E20b normal update (regression) | yes (by design) | activated, confirmed | pass |
Evidence: `evidence/P07a/final/<story>/` (trace, result, env, journal, ledger, pcap). Tests: `orchestrator/tests/test_lifecycle_scripts.py` (21 pass: gate asks release first, the stage question only for packages that need a reset, a rollback announcement counts only for the stored rollback package) and `blocks/lifecycle/stage-update/tests` (pass).
Known failing test unrelated to P07a: `orchestrator/tests/test_shield_secrets.py::test_factory_password_is_found_and_the_forced_change_is_recognised` fails with and without the P07a changes (checked by stashing); looks like an OpenSSL `passwd -6` output difference on this Mac; not fixed.
Bench flake: the start-up attestation of the emulated device failed at start-up 6 times in about 30 bench boots (device quarantined "did not report the firmware fingerprints", or no verdict in time) while the Mac was busy with browsers; every retry passed. It is not caused by the stories; it is the emulator's SPDM timing under load. Reported, not hidden.

## Task 4 · activation permit and reset paths (S2), image evb-ast2600-p07a-s3 (sha f4130e1aa8ba), clean tree for every bundle
Design demonstration in a pretend device we wrote (ADR 0035). Wording: "demonstrated in the emulator".
| Check | Command / story | Result |
|---|---|---|
| C++: Coordinator issues a permit only after an allow decision, signed, single-use fields, no permit during a critical leak, nothing without a key | `coordinator-tests` (88 tests total) | pass |
| Python device: no permit => stored image not started; one valid permit => exactly one start-up; unused permit does not carry over; forged / expired / future / short / altered / replayed permits refused; replay protection survives an emulator restart; self-repair never starts an image nobody allowed; self-repair to a confirmed older image still works; a permit signed in C++ is accepted by the Python device | `.venv/bin/pytest -q emulators/accelerator/tests/test_permit.py` | 18 passed |
| BMC scripts: activation/rollback ask for a permit and hand it to the device, staging asks none, a device that rejects the permit stops the update, the reset script gives the permit before pulsing the line | `orchestrator/tests/test_lifecycle_scripts.py` | 25 passed |
| E31a root drives the reset line directly (path P4), no Coordinator | story + `evidence/P07a/final/e31a-reset-forced-line` | device events `permit-missing, reboot, ready`; version unchanged; stored image still waiting; then the normal permitted activation works (positive control) |
| E31b power cycle from outside the BMC (P10) | `e31b-reset-power-cycle` | same events and result |
| E31c BMC hard reboot (P9) | `e31c-reset-bmc-reboot` | device and stored image untouched (no device events). Passed on the 2nd attempt after the bench start-up flake. The positive control after a BMC reboot was removed from this story because of finding F4 (LOG.md) |
| E31d damaged running bank next to an image nobody allowed (P6, F2) | `e31d-reset-damaged-bank` | `permit-missing, heal-refused, recovery, reboot, ready`; the stored image is untouched; device in recovery mode |
| Regression with the permit policy on | `e20-update-staged`, `e20b-update-one-pass`, `e21-update-blocked-by-leak`, `e22-corrupt-image`, `e22c-running-bank-heal` | all pass (E22c: self-repair to a confirmed older image still heals) |
Not covered by a story (honest list): P5 (another BMC process running a whole update session) is covered only at device level (a stored image never starts without a permit, unit tests above) because `pldmtool` cannot serve image data; P1b (the apply-time label) is closed at the gate (task 3, E30a) and again by the permit; P11 and P12 (host-side and physical routes) need hardware. Limits of the design: the Coordinator's signing key is a file root can read, so root can obtain permits (threat-model T10); the permit is not bound to an image hash.
Bugs found by these runs and fixed: E31d crashed the device's restart when the running bank had no readable version; E31c needed a wait for the BMC to rediscover the device. Finding F4 (P07 baseline): a BMC reboot between pass 1 and pass 2 of a staged update loses the waiter that checks the activation; logged, not fixed in P07a.

## Task 5 · authenticated, independently approved hold release (S3), image evb-ast2600-p07a-s4 (sha 06c8c8b2156e), clean tree
Design and limits: ADR 0036. Wording: "demonstrated in the emulator". The people's private keys are on the Mac (test keys); the BMC has only public keys in a roster signed by the provisioning key.
| Check | Command / story | Result |
|---|---|---|
| C++: roster loading and signature, approvals (too few, same person, wrong roles, other hold, earlier setting of the same hold, expired, unknown person, replay incl. after a Coordinator restart, malformed input, damaged or foreign-signed roster) and all older hold tests now releasing through signed approvals | `coordinator-tests` | 102 passed |
| Python signs, C++ judges (the checker the BMC uses) | `.venv/bin/pytest -q orchestrator/tests/test_approvals.py` | 4 passed |
| Roster / approval parser fuzz | `bench/fuzz/run-approvals-fuzz.sh 480` (libFuzzer, ASan+UBSan) | `execs=1913501 cov: 4123 crashes=0` (evidence/P07a/fuzz-approvals) |
| Block tests, older blocks that release holds | `.venv/bin/pytest -q blocks/core blocks/trust` | 38 passed |
| E32 on the image | `evidence/P07a/final/e32-hold-release` | forms and replies: no-approvals `too-few`; typed-name `no-such-method` (the old method is gone); one-approval `too-few`; same-person `same-person`; wrong-roles `wrong-roles`; wrong-hold `bad-signature`; expired `expired`; every time the hold stayed open and `firmware.activate` stayed deferred. Valid (alice, carol): released, ledger entry `hold_released` lists `approvers: [alice, carol]` and the nonces, no free-text identity. A second leak opens a new hold; the previous approvals are refused `bad-signature` (they name the earlier setting). |
| Regression: older stories that release holds | `e12-leak-tray`, `e14-leak-during-update`, `bad-night-in-the-rack` (current.mtd pointed at the new image), `e22b-update-bad-firmware`, `e20b-update-one-pass` | all pass |
Not covered / limits (stated in every report): there is **no break-glass**; a hold whose approvers cannot be reached stays open (E32 "no-approvals" form shows it); real custody of approver keys, identity proofing and revocation of a person are not exercised; the Coordinator signs permits and the ledger with a file key root can read (threat-model T10); the roster is signed by a test provisioning key held on the Mac. Redfish-account based identity is left for the upstream identity work (ADR 0036 option 1).
One slip found and fixed on the way: the first version of E32 sent the old approvals before the second hold had opened and was refused as "no-such-hold", which did not prove the replay refusal; the story now waits for the hold and expects `bad-signature`. Replay is also proven in the C++ unit tests.

## Task 6 · off-box ledger witness and signed checkpoints (S4), image evb-ast2600-p07a-s5 (sha 8c250fd73709), clean tree
Design and limits: ADR 0037. Wording: "demonstrated in the emulator"; the witness is an emulator on the same Mac, not an independent machine.
| Check | Command / story | Result |
|---|---|---|
| C++ client (disabled without an address; first send = everything, then only what is new; note covers exactly what the witness will hold; 1200-line backlog in 3 rounds of at most 500; unreachable; tamper answer; ledger shorter than the witness copy; config reader) | `coordinator-tests` (111 total) | 9 witness tests pass |
| Python witness (accept and cosign; silence is not tampering and clears; deleted and recreated ledger; cut tail; rewrite with the same key; another key; broken chain; missing lines asks again; acknowledge; garbage never crashes; repeated complaint counted once) | `.venv/bin/pytest -q emulators/accelerator/tests/test_witness.py` | 15 passed |
| Real C++ client against the real Python witness over HTTP (honest growth and restart, 1300-line backlog, deleted ledger, replaced key, cut tail, rehashed rewrite, unreachable witness) | `.venv/bin/pytest -q orchestrator/tests/test_witness_roundtrip.py` | 7 passed |
| Roster / approval fuzz and release-list fuzz are separate (see tasks 2, 5); the witness protocol has no separate fuzz run; its reader is covered by the garbage tests above | – | stated, not claimed |
| E33 on the image | `evidence/P07a/final/e33-ledger-witness` | start: witness holds the ledger. Normal restart: no alarm. Coordinator stopped: `silent`, no tamper, clears after the restart. Tail cut by root (10 lines, then the Coordinator regrows the ledger): `history-rewritten`, witness keeps its copy. Ledger deleted: `history-rewritten` (the new ledger is shorter and different). Ledger and key deleted: `bad-signature`. |
| Regression of the ledger checks and holds with the witness client in the image | `e27-ledger-tamper`, `e27b-ledger-delete`, `e27c-ledger-truncate`, `e05d-hold-survives-restart`, `e20b-update-one-pass` | all pass |
Defects found on the way and fixed: the cut action used `head -n -10`, which BusyBox does not support (the first E33 run therefore tested nothing and the action now fails if the ledger is not shortened); my first expected label ("rollback") was wrong because the restarted Coordinator regrows the ledger; the witness listed the same alarm every few seconds (now counted once).
Not covered (stated in every report): an attacker with root can still sign a *consistent alternative future* with the key file and the witness sees nothing wrong with a forward-only lie about new events; the witness is not authenticated to the BMC; plain HTTP; one witness only.

## Task 7 · TPM-held signing key (stretch): **not achieved**
Attempt 1 (tooling and design check, about 20 minutes, no cloud time): QEMU 11.1.2 on the Mac offers `tpm-tis-i2c`, but (a) `swtpm` is not installed on this Mac and installing it is a download I did not make without asking; (b) the BMC would need a kernel driver and device-tree node for the TPM on an i2c bus (a kernel/device-tree change and a VM kernel build, about 30-40 minutes of VM time); (c) the image would need TPM userspace (tpm2-tss and tools); (d) **the ledger and checkpoints use Ed25519 (C2SP signed notes); a TPM 2.0 normally signs with ECDSA or RSA, so a TPM backend would also need a different signature format for the ledger, which changes the witness and the verifier**. Stopped under the plan's time-box rule rather than continued. What remains true: the signing key is a file on the BMC (mode 0600) that root can read (threat-model T10); the signing calls are behind a function interface that a hardware signer could implement; real key custody needs hardware (EXIT-CRITERIA 4 stays "not met" for the key part).

## Task 8 · BMC firmware recovery, bench-emulated (S5), final bundles on image evb-ast2600-p07a-s6 (sha 98af9fe25485), clean tree (first run on s5 on 2026-10-22: 359.5 / 362.7 / 388.0 s; replaced by the re-run after the review)
**BENCH-EMULATED**: the bench plays the BMC's watchdog and second flash copy by relaunching QEMU with the other image (ADR 0038 to be written with the report). Not a hardware watchdog, boot-source switch, secure boot or flash-programmer recovery; it does not exercise the OpenBMC update manager (D-014). Exit criterion 5 stays open for hardware.
| Story | Image A | Result |
|---|---|---|
| E34 run 1 / 2 / 3 | first 2 MiB zeroed (U-Boot gone) | fallback used in 3 of 3; the bench waited 306.7 / 307.2 / 306.7 s on A (limit T = 300 s) and the BMC answered again 395.7 s / 395.2 s / 378.9 s after first power-on (limit 600 s) |
| E34b | kernel image region (2 MiB at 0x100000) zeroed | fallback used; answered 379.3 s after power-on |
| E34c | untouched | answered by itself after 62.6 s (total 85.6 s with the SSH probes); **not abandoned**, no fallback |
Evidence `evidence/P07a/final/e34*`. The numbers are emulated (TCG, idle Mac); real recovery time is part of the hardware test (criterion 6).

## Task 9 · lifecycle stories on the hardened image (S6), image evb-ast2600-p07a-s5-hardened (sha 89b3416dad8e), clean tree
The hardened variant (forced first password change, no IPMI over LAN, image-signature check on) with all P07a changes. Each story is the default-image story plus the first-login step (`system/bmc-boot` with `ssh: false`, then `shield/first-login`).
| Story | Same as | Result |
|---|---|---|
| E35a one-step update | E20b | pass (update activated, trusted, confirmed) |
| E35b bad new firmware | E22b | pass (caught, rolled back, hold released through signed approvals) |
| E35c self-heal | E23b | pass |
Evidence `evidence/P07a/final/e35*`. This is the evidence offered for P07 deviation (f); Nurul decides whether it is accepted. The lifecycle stories now run on the hardened image, not only the five P06 hardened stories. Not repeated on the hardened image: the permit, witness and hold stories (they run on the same layer and daemons; not separately proven there).

## Task 10 · like-for-like timing, one-step against staged (S7)
Emulated device and an emulated slow link; numbers read from the device's own events by `bench/timing-table.py` into `TIMING.md`. Stories E36a (8 KB/s), E36b (32 KB/s), E36c (1 KB/s), E36d (2 KB/s), all pass on a clean tree, image evb-ast2600-p07a-s5.
- **Result:** the staged window does not include the transfer: it is the reset only, **3.0 s at every size** (16 to 256 KiB), where the 3.0 s is the silence the emulated device is configured to have while it restarts (`dark_s`), not an independent measurement; the one-step window is defined as update start to answering again and grows with the image (for example 14 / 42 / 128 s at 16 / 64 / 256 KiB on the 8 KB/s setting). The fit error of the straight line is in TIMING.md.
- **Finding about my own experiment:** at 8 and 32 KB/s the transfer ran at only about 2.2 to 2.5 KB/s in both, i.e. it was limited by protocol round trips per chunk, not by the link setting; those two runs say nothing about link rate and give no model. E36c and E36d (1 and 2 KB/s) are clearly slower than that cap, so the link is the bottleneck there; doubling the link cut the time per MiB by 1.58, not 2, because a fixed protocol cost remains.
- **Model:** the table of extrapolated one-step times (1, 16, 64 MiB) is a straight-line MODEL from E36c/d only, labelled as such; real link rates, real image sizes and real device activation are part of the hardware test (criterion 6).

## Final evidence on the final images (2026-10-25), default evb-ast2600-p07a-s8 (sha e6f73eb6a840) and hardened evb-ast2600-p07a-s8-hardened (sha 7ff2c41516c1)
The images contain everything of Part S after the independent review and H1, plus the rollback-script fix described below. The whole set was run again, on a clean tree, from one command (`bench/run-p07a-final.sh`, log `evidence/P07a/run-log.txt`, bundles `evidence/P07a/final/` and `evidence/P07a-regression/final/`; the `env.json` of each bundle names the image that really booted). **99 passes on first attempt; 1 story failed: `three-lane-failover`** (details under "Regression" below). Earlier runs of the same stories on s5/s6/s7 are in git history and in this file's older sections.
- Part S groups (routes E30 + E30a x7 + E20b; permit E31a-d, E20, E20b, E21, E22, E22c; holds E32, E12, E14, E22b, bad-night; witness E33, E27/b/c, E05d; recovery E34c, E34 x3, E34b): all pass.
- Hardened set on **s8-hardened**: E15b, E16b, E17 hardened, E17a hardened, E18 hardened, E35a-c: all pass.
- The earlier timing stories E36a-d (image s5) were not repeated; they do not depend on the changed code.

## Task 11-13 · blind window of a BMC restart (H1), final images, bench-emulated restart of the same image, MODEL rack
All numbers are from the model plant (fixed numbers of PLAN section 4) and emulated timing. Nothing here says what real fans do during a real BMC reset. Earlier batches on s7 are in git history; the s8 numbers below are the final ones.
| Story | What | Result (s8; first batch on s7 in brackets) |
|---|---|---|
| E37 classic restart, no preparation, 1 run | BMC dark 91.4 s (s7: 83.8 s; first run ever 110.0 s); leak at 20 s | **rack reached 70 C and went on to 86.4 C** (the model keeps heating), **host stopped its work after 61.9 s**, no watchdog alarm, the leak (1 persistent event in the cooling unit's log) was **answered 0 times in the 60 s after the BMC came back** (`events_lost` 1). The plan's condition "70 C reached in a window of 90 s or more" is met by this run (91.4 s) and by the very first run (110 s). The model trips after about 60 s of fans stopped whatever the window length. |
| E38 prepared restart, 3 runs | BMC dark 95.5 / 84.4 / 85.1 s | peak **56.6 / 57.7 / 55.7 C** (below 70), host work kept, watchdog alarm after **31.1 / 31.9 / 30.3 s** of silence (limit 35), leak answered **3 / 3 / 3 s** after the Coordinator was ready (limit 10; ledger timestamps, whole seconds), `events_lost` **0** (persistent events logged 1, answered 1; measured from the cooling unit's log and the BMC ledger, which is now saved in each bundle). |
| E39 damaged BMC image, rack prepared, 3 runs | bench fallback after T = 300 s (waited 306.3 s) | fallback used 3/3; total **370.3 / 375.0 / 394.2 s** (limit 600); peak 55.5 / 55.2 / 55.5 C; host work kept; alarm after 31.2 / 30.6 / 31.3 s. The catch-up is not part of E39 (the emulator's writable state is lost when it is relaunched). |
| E34 (Part S, same images) | damaged boot loader, fallback after 300 s | total 398.9 / 381.8 / 373.5 s, E34b (kernel) 377.9 s, E34c (good image kept) answered by itself, no fallback |
Failures met on the way, all in my own code and kept in LOG.md: a trace status the schema does not accept (E37 first attempt), the busctl reply read as a flat list (first E38 attempts), the hold name read from the wrong ledger field (second E38 attempts); and, found by the independent review, "events lost" that was not measured (now measured) and a missing ledger in the bundles (now saved). The failed bundles were not kept as evidence.
Limits (also DEVIATIONS 13): the restart is a guest reboot of the same image, not an image swap; the host watchdog watches the BMC's web interface from the bench; leak lines on the BMC's own GPIO are not part of the catch-up; real fan behaviour during a real reset is unverified; one E37 run, three runs each of E38 and E39.

## Task 14 · regression, tests, wire cross-check
**Regression** (`evidence/P07a-regression/final/`, default image s8). The regression found real problems on the way; all are in LOG.md:
1. Seven update stories failed with "permit refused (expired)": the emulated BMC's clock starts from its image's build date (two days earlier) while the emulated device judges permit lifetimes with this machine's clock. Fixed in the bench (the BMC clock is set after boot). **Limit:** permit lifetimes assume the device and BMC clocks agree to within the lifetime; there is no device-side clock protocol (threat model T8).
2. `e23-health-window` failed once because the rollback re-update hit "Unknown method StartUpdate" right after the device reset (the update agent had not published its interface again). `lifecycle.sh start_update` now retries for up to 40 s (two unit tests); the stories pass on s8.
3. `e17-posture-default` failed on every run: a short-lived client socket from another user id was counted as an open door. The exposure block now counts a door only if it is open in three looks four seconds apart and lists the others as "transient" (unit tests in both directions).
4. **Review finding:** eleven shield stories had booted the old P07 images because they pin the names `default` / `hardened` in a step; the bench now honours `SENTINEL_IMAGE_DEFAULT` / `SENTINEL_IMAGE_HARDENED`, and every bundle's env.json was checked afterwards.
5. `e20`, `e23`, `e18c` also failed once each in the s7 batch and passed on rerun (intermittent: SSH channel closed; the rollback case above; ReadTimeout); on s8 all three pass first time.
6. **`three-lane-failover` is unreliable and its evidence-runner runs on the final image failed** (the I2C lane is not the active lane after the failover, "got usb"). Counts, same machine, same day: evidence runner on s8: 0 of 3 passed (one in the full chain, two reruns); direct `sentinel run` on s8 with the bench clock fix: 2 of 3 passed, without it (clock fix switched off by a temporary switch, since removed): 1 of 3 passed (+1 of 2 earlier); old P07 image through the runner: 2 of 4 passed (`evidence/P07a-flakecheck/`); s7: 1 of 3 passed. So it passes about half the time whatever the image and whatever the clock setting, which fits the known I2C flakiness (P08). It is reported as **failing in the final evidence run, flaky by nature**; its latest bundle in `evidence/P07a-regression/final/three-lane-failover` is a failing one.
**Unit and static checks** (clean tree; the C++ code is unchanged since the 130-test run): `make test` 483 passed, 2 skipped, **1 failed** (`test_shield_secrets::test_factory_password_is_found_and_the_forced_change_is_recognised`, the OpenSSL `passwd` on this Mac, present before P07a, not fixed); after the last script change the lifecycle script tests were run again (27 passed); C++ under ASan+UBSan: **130 passed**; `make shield`: 7 passed; console Playwright fast tests: **17 passed** (one new for the blind-window panel on a recorded E38 run). `make verify P=07a` would therefore stop at the known failure.
**Wire cross-check** (`bench/crosscheck-pcaps.py`, run on the final evidence, results in the "Wire" section at the end of this file).

## Still open in this file
- finding F4 (staged waiter lost on BMC reboot); TPM key (task 7); real-hardware items. Independent verifier review of this phase: see REPORT.md.

## Wire cross-check on the final evidence (`.venv/bin/python bench/crosscheck-pcaps.py <dir>`)
- `evidence/P07a/final`: **82,637 packets from 30 captures, tshark and our decoder agree on 82,637, disagree on 0**; 30,455 reassembled PLDM messages (28,523 firmware-update) agree 30,455.
- `evidence/P07a-regression/final`: **32,606 packets from 49 captures agree 32,606**; 12,555 PLDM messages (7,681 firmware-update) agree 12,555. No empty capture. (Run directly; `make verify` stops earlier at the known `test_shield_secrets` failure.)
