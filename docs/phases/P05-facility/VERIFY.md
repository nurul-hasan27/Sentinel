# P05 · VERIFY (real commands, real output)

Build: image `evb-ast2600-p05` sha256 prefix **281d3b24bf02** (BitBake logs on the VM: build-evb-ast2600-p05.log; five builds, the last 3 min) · QEMU 11.x (Homebrew; patched fork for I²C/USB lanes) · Date: 2026-10-21 · Emulated, not real hardware. Cooling unit = simulator. Power-off is a request. Redfish LeakDetection route = prototype (unmerged upstream change).
Evidence batch: `bench/run-p05-evidence.sh`, every run from a clean tree (the script refuses a dirty tree), 42 runs: **41 pass, 1 fail** (see check 7). Summary lines: `PASS/FAIL <phase> <story>`.

| # | Check | Story / command | Result | Evidence |
|---|---|---|---|---|
| 1 | F1 detector (E12) | `e12-leak-tray.yaml` | PASS: QMP edge on `gpioV4` (LEAK_TRAY) → the BMC's own leakdetector records a Critical leak (journal line, probe journal) → Redfish LeakDetector `tray` reads Critical → SSE event `Environmental.1.1.LeakDetectedCritical` **0.67 s** after the edge (limit 5 s); on clear: grade 0, detector OK | evidence/P05/final/e12-leak-tray |
| 2 | F4 graded response | E12 | PASS: ledger order `facility_received, verdict(grade 2), actuation close_valve (ok, read back SetPoint 0 from the simulator), hold_set leak-critical, actuation request_power_off`; `firmware.activate` and `host.power_cycle` → **defer** while the hold is open; after clear the hold stays; `firmware.activate` still defer; after a named person (operator) releases it → **allow**. Power-off step text: "request delivered to the state manager; this emulated board has no power-off unit, so nothing was switched" (ADR 0020) | same |
| 3 | Warning grade | `e12b-leak-drip-pan.yaml` | PASS: grade 1 `inspect`, valve stays open (read back), no hold, no power request, `firmware.activate` allow. The Redfish page shows Critical (the carried route has no level; documented) | evidence/P05/final/e12b-leak-drip-pan |
| 4 | E13 pump failure | `e13-pump-fail.yaml` | PASS: pump 2 fails in the simulator → the BMC finds it by polling → SSE `Environmental.1.1.PumpFailed` → hold `cooling-degraded` + `reduce-load`; `firmware.activate` defer; restore → the rule closes the hold (`rule:pump-restored`) → allow | …/e13-pump-fail |
| 5 | E14 leak during update | `e14-leak-during-update.yaml` | PASS: activation allow, then leak, then **defer**; after clear + release → allow. Decision only, no real flash | …/e14-leak-during-update |
| 6 | Flagship (re-run after review, run 20261021T045701) | `bad-night-in-the-rack.yaml` | PASS (28 steps, 3 min 20 s): fatal report → drain + hold; cable A cut → failover to B; leak → grade 2, valve closed, hold, SSE 0.65 s; unplug + BMC restart; copied-certificate part → **rejected at CHALLENGE**, `device.use` denied; a person acknowledges the earlier memory-error hold, then `firmware.activate` is **deferred by rule `leak-blocks-firmware`** with holds `[device-untrusted:1_9, leak-critical]` (the leak hold survived the restart; ledger entry 20). Not shown: an "allowed before the leak" step (the memory-error hold is already open by then) and a release of the leak hold (E12/E14 show those). The `--step` mode was not run in the batch; the recorded terminal (terminal.cast) and a console replay fixture exist; ledger verifies; edit of entry 1 → "LEDGER BROKEN at entry 1". | …/bad-night-in-the-rack |
| 7 | Failover 3x in a row (carried 2) | e02, hbm-error-cable-cut, e03, path-switch × 3; three-lane-failover × 6 | e02 3/3, hbm-error-cable-cut 3/3, e03 3/3, path-switch 3/3 PASS. **three-lane-failover 4/6 before the fix, 6/6 after** (see "I²C fix" below). Before: r2 the I²C lane gave no answer after the switch (usb used instead), r5 the BMC could not set up the I²C endpoint at all (discovery). Neither is an acknowledgement-latency effect (timeouts were 4 s, host quiet): the I²C lane bring-up is intermittently unreliable. Recorded, not hidden; BACKLOG item | evidence/P05-failover/final/* |
| 8 | Latency attribution (carried 2) | `bench/latency-experiment.py` | Table in LATENCY.md; host CPU contention owns the late acks (59/1,000 with 4 busy loops vs 1–6/1,000 quiet); stopping Coordinator/spdmd did not change it | evidence/P05/latency/results.jsonl, LATENCY.md |
| 9 | SSE (carried 1) | E04, E05, E12, E13 | PASS: E04 and E05 assert an SSE event `ResourceEvent.1.3.ResourceStatusChangedCritical` for the Coordinator's verdict; E12 `LeakDetectedCritical`; E13 `PumpFailed`. `/var/log/redfish` lines read on the BMC: evidence/P05/bmc-facts.txt (leak line, then the Coordinator's verdict line). Found and fixed on the way: bmcweb runs no file watcher with redfish-dbus-log (patch 0005); Environmental registry not compiled in (patch 0006) | LOG.md, ADR 0021 |
| 10 | tests/ for older blocks (carried 3) | `make test` | PASS: 240 passed, 2 skipped; contract test requires `tests/` for every block (28 blocks) | below |
| 11 | Regression P01–P04 on the P05 image | 20 runs | PASS 20/20 bundles (hello-bmc, reboot-check, e01, e05b/c/d, e27/b/c, hbm-error-to-verdict, lane-i2c, lane-usb, e06–e11 (not e10u), forged-part-refused). Variant stories e10u and forged-part-refused-unfixed need the unfixed/nobindfix images, which were not rebuilt; their P04 evidence stands | evidence/P05-regression/final |
| 12 | Coordinator C++ tests | `make cpp-sanitize` (ASan+UBSan) | PASS: 55 tests (was 39), incl. 11 facility tests, fake-CDU valve tests | below |
| 13 | Console | `npm run build`, Playwright | PASS: tsc clean; 15 Playwright tests incl. grade panel on the recorded E12 run | console/tests |
| 14 | Wire cross-check | `make verify P=05`; `crosscheck-pcaps.py` on P05, P05-regression, P05-failover | P05/final 206/206 agree; P05-regression 12,485/12,485 (reviewer); P05-failover 12,056 of 12,057, the one "disagree" being the EMPTY usb.pcap of failed run r5 (never reached the USB lane) | below |
| 15 | Honesty labels | contract test + UI | simulator / prototype / emulated labels in block.yaml, READMEs, story audience notes, grade panel footer | tests |

## Raw outputs
```
$ make test
240 passed, 2 skipped, 1 warning in 77.32s
$ make cpp-sanitize | tail -3
[==========] 55 tests from 13 test suites ran. (1165 ms total)
[  PASSED  ] 55 tests.
$ .venv/bin/python bench/crosscheck-pcaps.py evidence/P05-failover/final | tail -1
TOTAL 12057 packets from 42 captures: tshark and our decoder agree on 12056; disagree on 1   (the 1 = empty usb.pcap of failed run r5)
$ cd console && npx playwright test | tail -2
15 passed (1.4m)
```
Image size: 67,108,864 bytes (the same 64 MiB flash image as P04, nothing truncated); boots to Redfish in 41–47 s.

## Differences from the plan (all recorded in LOG.md)
- SSE needed two small local bmcweb patches (0005 watcher, 0006 Environmental registry) that the plan did not know about; leak/pump event ids are announced by the Coordinator (the leak daemon's own events carry no Redfish id in the journal on this image). ADR 0021.
- The leak detector reaction was 14 s when injected right after boot; `facility/leak` now waits (settle_s 30).
- Flagship order: leak before the BMC restart (SSE after a restart was lost once, not reproduced).
- Power-off: request only; the board has no power-off unit.

## Added after the independent review (verifier subagent)
- **3/3 failover criterion not met for three-lane-failover (4/6)**: a plan requirement not met, flagged to Nurul for a decision (accept as a recorded deviation and move I²C reliability to P08, or fix it in P05). The other four failover stories are 3/3.
- **Image size**: the flash image is the same 67,108,864 bytes as P04 and BitBake finished (an oversized rootfs fails the build). On the running BMC `evidence/P05/bmc-facts.txt` shows entity-manager 1,041,068 bytes and the leakdetector service active. No separate rootfs size table was taken.
- **SSE timing** is asserted for leaks only (0.67 s / 0.65 s). E04/E05 assert that the Coordinator's verdict event arrives, without a time limit.
- **E01 on the P05 image** (one run, story conditions): 5 of 1,000 reports unconfirmed (10 "no answer" events) at the default 1.0 s timeout, against about 2 per 1,000 in the isolated quiet-host experiment on the P04 image and 20 per 1,000 measured under load in P04. The plan's "E01 x3" was not repeated.
- **Labels**: the block status vocabulary has no "simulator" value, so `facility/cdu` and `facility/pump-fail` are `prototype` with SIMULATOR in every title, summary and README; `observe/redfish-events` is now `prototype` because it depends on two unposted local bmcweb patches.
- **Power-off step** is shown as "request delivered", not "done"; its ledger `ok` means the state manager received it.
- **Hops not traced**: the handler unit to Coordinator hop has no probe event of its own (the journal shows the handler unit start and the ledger shows the report). The pump failure reaches the BMC by the Coordinator's poll, not by a pushed event.
- Older assertions show failure-hint text as the detail even when they pass (accelerator, attach-device, ledger-verify): an old pattern, listed in BACKLOG.

## I²C fix (after Nurul asked to fix it before closing)
Cause (two, both ours, neither latency): (1) r2: the bench waited only until the *first* lane was discovered by pldmd; the first report after the switch went to the I²C lane while pldmd was still discovering the device there, so it got no acknowledgement (journal shows mctpd probing interface 9 meanwhile). (2) r5: the first `SetupEndpoint` on the I²C interface, right after the mctpd restart, answered "Request failed"; the bench gave up at once. Fix: `signal/accelerator` waits (up to the discovery timeout, then 1.5 s quiet) until pldmd has asked for the PDRs on **every** attached lane (new per-lane record in the emulator); `bring_up_lanes` retries `SetupEndpoint` up to 3 more times 4 s apart. Tests added (2 block tests). No image change.
Result: `three-lane-failover` **6/6** pass (evidence/P05-failover/final/three-lane-failover-fixed-r1..r6). The multi-lane stories were re-run once after the change: path-switch, lane-i2c, e02-lane-cut, hbm-error-cable-cut, bad-night-in-the-rack, e05-fatal-drain all pass (evidence/P05-after-i2c-fix/final). The original 4/6 runs (r1..r6) stay in the evidence as the "before".
Counting the full set: three-lane-failover is now 4/6 before and 6/6 after; the PLAN's 3/3 criterion is met by all five failover stories.
