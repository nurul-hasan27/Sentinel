# P09 · Close the open items, polish, soak, final report, hardware kit — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-28   ·   Builds on: P08 (closed 2026-10-28, tag phase-08-done), P07a, P07 exit criteria.
Scout reports (read-only, 2026-10-28, Mac only, nothing installed or posted): summarised in section 3; claims are marked [fact] (with link/date), [inference] or [unverified]. Milestone: M3 "complete" is after this phase.

## 1. In plain words
P09 does two jobs. First it tries to close the open items we carry: the lost "waiting for activation" after a BMC reboot (F4), the evidence key held in a TPM, the unexplained I²C stall, a backup-BMC update story (E39b), a hold release tied to a real Redfish login, and the rack and monitoring gaps from P08. Then it does the finishing work promised since the beginning: a polished presenter mode, three flagship stories, a long soak with footprint numbers, a triaged CVE list, the final report and a recording script.
**Real hardware cannot be tested in this phase: there is none.** What we can honestly deliver is a hardware validation kit (scripts and a checklist) ready to run on a borrowed or bought board; criterion 6 stays "Not started" until someone runs it on real hardware.
At the end you can show: every earlier claim re-run on the final images, the items above closed or honestly reported as not closable in the emulator, and a final report where every number links to a saved run.

## 2. Scope
Three stages with a stop after each (you accept the evidence per item before the next starts).

**Stage A, closure engineering (one image rebuild, s16 + s16-hardened):**
- A1 **F4**: a pending staged activation survives a BMC reboot (persistent marker + boot-time unit); the trust check, attestation and health window still run after the late activation. Story E31e.
- A2 **TPM-held ledger key** (P07 criterion 4, key part). Story E42. Design choice in Q1.
- A3 **mctpd I²C stall**: check whether our kernel has the 2026 mctp-i2c fixes, collect the diagnostic evidence, fix or report. Success is defined in section 7 (fix, or a documented cause, or an honest "not found" after the timebox).
- A4 **Hot-plug re-discovery** (P08 deviation 5): a QEMU model change so a device can reset and forget its endpoint id; story E41b.
- A5 **E39b**: update the standby BMC first, fail over, then update the old active, with the leak hold kept. Bench-emulated (image swap by relaunch), labelled.
- A6 **Hold release with a real Redfish identity** (P07 criterion 3): an OEM action through bmcweb that passes the logged-in user and role; the Coordinator accepts it only from the bmcweb unit; the ledger records the identity. Story E32b. Limits in section 10.
- A7 **Rack and monitoring gaps from P08** (deviations 11-17): power as D-Bus sensors and `Control.Power.Cap` on the emulated BMC so Redfish `EnvironmentMetrics` shows it and E40b can compare the exporter with Redfish; rack-level holds by polling prefixed LogEntries through the aggregator (no event forwarding); a labelled OEM ramp-rate limit; E24b (satellite restart and re-registration with recorded times, "listed within 60 s" as an assertion); E41 time-to-traffic assertion.
- A8 Re-check our bmcweb patch 0007 against bmcweb 93147 (merged 2026-10-15) before rebasing.

**Stage B, final polish (mostly Mac; the soak runs on the cloud host):**
- B1 Presenter mode, `run --speed`, composer polish, the console screens left on the list (break-it, what-it-took, impact, data contract).
  **Design reference:** your Design canvas (https://claude.ai/artifact/GxDMyeApbqCkXzrLYqm1FS; boards Main, Journey, Evidence, BreakIt, Compare, Data, Effort, Impact, Presenter) is the look to build the screens from. At the start of Stage B (not before, so it reflects what Stage A really changed) I update that canvas with small edits only, no full redraw: add boards for the screens that now exist (Rack and power chart, Blind window, Peer failover and takeover, TPM-key state, Redfish-identity hold release, Soak and footprint), and fix the existing boards where the workflow changed (labels "emulated / model / prototype", run bundles, the plain/engineering toggle). Boards that still match are left untouched. Your approval of the canvas edits comes before the React screens are built.
- B2 Three flagship stories (section 8), each with a recorded bundle and a replay.
- B3 Full regression on the final images (default and hardened) plus all P08 and P09 stories.
- B4 **Soak**: 24 h baseline (Q3) with repeated update and rollback cycles, a recorder for memory, descriptors, restarts, journal size; footprint numbers (flash/rootfs size per package via buildhistory, RAM, CPU).
- B5 CVE triage of the image's advisories (123 listed, 37 at CVSS 7 or higher at P06): sbom-cve-check with the Yocto VEX manifest first, then written OpenVEX statements with public justifications.
- B6 Upstream status table, final report "Where open BMC stacks lag, and what I built" (every number linked to a bundle), demo recording script and manager one-pager.

**Stage C, hardware validation kit (no hardware run):** preflight script, flash and restore procedure, power-cut loop (reusing openbmc-test-automation's `test_ac_cycles` and `lib/pdu`), soak recorder, DMTF Redfish Service Validator run, exporter-versus-Redfish diff, checklist where each result must say "real hardware, board X". Dry-run against the emulator only.

**Out of scope (and why):**
- Running anything on real hardware (none available; criterion 6 stays Not started).
- PQC in spdmd (the base spdm chain and all PQC changes are still unmerged; stays in the backlog).
- Posting or filing anything upstream, including F4 or the mctp findings (D-014 gate: after the project is complete and you decide).
- Event or SSE forwarding through the aggregator; a competing change for bmcweb 95483; an own redundant-BMC state manager.
- Making the TPM resist root (it protects the key at rest, not from a root process that is using it).

## 3. What already exists (research summary)
| Need | Found | Decision | Reason |
|---|---|---|---|
| TPM in QEMU | `tpm-tis-i2c` on `aspeed.i2c.bus.12` addr 0x2e of ast2600-evb with the swtpm backend; QEMU functional test `test_aspeed_ast2600_buildroot_tpm.py`; backend builds on macOS [fact: QEMU tree, 2026]. swtpm 0.10.2 in Homebrew, BSD-3-Clause, arm64 and x86_64 bottles [fact: formulae.brew.sh, 2026-10-28]. OpenBMC user report 2023 [fact: openbmc list 2023-May/033404] | integrate | QEMU device and swtpm as they are; our kernel config, device registration and meta-security tpm2 packages. Kernel option `CONFIG_TCG_TIS_I2C` and tpm2-tss/tools in our image are [unverified] |
| Ed25519 in a TPM | libtpms defines `TPM_ALG_EDDSA` but ships it switched off (`ALG_EDDSA NO`, `ECC_CURVE_25519 NO`, master 2026-10-24) [fact] | new (design choice) | swtpm cannot sign Ed25519: either seal the Ed25519 key in the TPM and open it into RAM, or change signatures to ECDSA P-256 held in the TPM. See Q1 |
| mctpd stall | CodeConstruct/mctp #177 (periodic discovery for point-to-point links only, not I²C, open PR 2026-09-11), #174 (open), #165 (open); nothing matches our symptom (read through #181). Unreleased since 2.7: a stale-object fix [fact: 2026-10-23] | integrate the bench fix; new diagnosis | upstream will not fix it for us |
| mctp-i2c kernel fixes | duplicate RX on `I2C_SLAVE_READ_REQUESTED` (ae4744e173fa), uninitialised read bytes on i2c-aspeed, an skb leak (CVE-2026-43457), a length check moved [fact: lkml Jan-Apr 2026] | modify | whether dev-6.18 carries them is [unverified]: first check in Task A3; backport as `patches/linux` if missing |
| Reset device with new EID | mctpd has `Recover`, `Connectivity`, `Remove` [fact: mctpd.c]; no QEMU endpoint that resets itself | new | add a reset-and-forget command to our own `mctp-i2c-bridge` model (ADR 0007) |
| F4 persistence | pldm 93800 (NEW, ps6, CR+1, updated 2026-10-22) says post-reset activation verification is not implemented; bmcweb 95483 WIP since 2026-10-09; phosphor-bmc-code-mgmt saves only priority and purpose [fact]. No upstream design for a pending activation across a BMC reboot [inference] | new, carried as our patch | coordinate with the 93800 author after D-014 |
| E39b | RBMC design 70233 and 71535 stalled (NEW, last 2025-11 and 2024); it defines no update order; PDI `State/BMC/Redundancy` merged [fact] | new flow reusing the PDI property names | our P08 peer service is the base |
| Redfish identity | bmcweb runs as root by default; its experimental non-root mode is "expect many things to be broken"; bmcweb checks privileges itself and passes no user to D-Bus; no upstream use of sd-bus sender credentials or polkit found; 88948 (audit hook that records the user, open) [fact] | new | uid cannot tell bmcweb from a root shell; use the caller's systemd unit instead |
| Page validation | `promtool check metrics` (Apache-2.0), prometheus/OpenMetrics Go validator and test cases (Apache-2.0), prometheus_client 0.26.0 parser (already used). promtool is not a full OpenMetrics 1.0 validator; OM 2.0 is experimental [fact] | integrate | add the validators to `make verify` |
| Redfish values to compare | bmcweb EnvironmentMetrics fills `PowerWatts` from the sensor with Purpose `TotalPower`; cap via `Control.Power.Cap`; TelemetryService and MetricReports live [fact: bmcweb c846fb5] | integrate | needs our power model on D-Bus (P08 deviation 6) |
| CVE triage | Yocto 6.0 removed cve-check; sbom-cve-check (GPL-2.0) plus `vex.bbclass` is standard and accepts OpenVEX and a simple annotation YAML [fact]; our ADR 0027 uses 1.3.5 | reuse | triage is mostly annotation files; whether our P06 scan used the VEX manifest is [unverified] |
| Soak and footprint | oe-core `buildhistory`, `buildstats`; phosphor-health-monitor (design doc, active); openbmc-test-automation `test_bmc_stress_buster`, `test_bmc_upload_stability`; no 24-72 h BMC soak framework found [fact/inference] | reuse + a thin recorder | recorder is ours |
| Ramp rate | DMTF Control v1_8_1 has no ramp or slew property; nearest are `ControlDelaySeconds`, `DeadBand`, `Increment` [fact] | new, labelled OEM | not a standard |
| Satellite holds | aggregation forwards GET only; satellite LogServices are readable through the aggregator; event forwarding not documented; 92257, 93930, 71685 in flight [fact] | integrate by polling | do not overlap in-flight changes |
| UpdateService route | 95483 NEW and idle since 2026-10-09 [fact] | modify | our gate as a local patch on the existing route; no competing Staged-task change |
| Hardware | every cheap OpenBMC board in the tree is AST2500 (ASRock Rack e3c246d4i class, about USD 150-400 used, unverified 2026 price); AST2600 EVB or AMI MegaRAC dev kit is quote only (likely USD 1-3k, unverified); borrowing a lab server is free but read-only [fact/inference] | kit only | see Q4 |
Open upstream work to coordinate with (nothing is contacted): Abhist Chauhan (Intel; 93800, 95483), Jino Abraham (SPDM chain), Ninad Palsule (QEMU TPM), Matt Spinler (RBMC), CodeConstruct (mctp), Ivan Mikhaylov (88948).

## 4. Design
- **F4 marker:** when pass 1 finishes, the update agent writes `/var/lib/sentinel/pending-activation.json` (device, image digest, time) atomically; a boot-time unit re-creates the waiter if the marker exists and removes it after the late activation has been followed by attestation and the health window. Lives in `meta-sentinel` lifecycle units; no change to pldm beyond what P07a carries.
- **TPM key:** swtpm on the Mac as the TPM backend of the BMC's QEMU; kernel `CONFIG_TCG_TIS_I2C` and the device registered at boot; `tpm2-tss`/`tpm2-tools` in the image. Recommended design (Q1): the ledger's Ed25519 key is sealed to the TPM (a primary key plus a sealed blob on disk) and unsealed into the Coordinator's memory at start; the clear key file no longer exists. Alternative: ECDSA P-256 signing inside the TPM (changes ledger, permit and checkpoint formats). An ADR records the choice.
- **I²C stall:** step 1, kernel check; step 2, instrument a failing run (`ip -s link` on the mctp-i2c interface, dmesg for aspeed-i2c timeouts, mctp tracepoints, wire capture) and test the hypothesis from the scout that the frame never reaches the bus (TX flow, bus lock or multi-master collision in QEMU's Aspeed I²C model) [inference].
- **Reset device:** new control command in the QEMU `mctp-i2c-bridge` model: the device drops its endpoint id and answers as unconfigured; mctpd must find it again (Recover/rediscovery) with no bench `Remove`/`SetupEndpoint`.
- **E39b:** the peer pair from P08; the standby is relaunched on the new image (bench image swap, labelled), proves healthy and in sync, takes over; the old active is then updated. Holds stay open throughout.
- **Identity:** a bmcweb OEM action (`#Sentinel.ReleaseHold`) that calls the Coordinator with the session's user name and role; the Coordinator accepts the call only when the D-Bus sender's systemd unit is `bmcweb.service` (sender credentials), requires a role different from the one that caused the hold, and writes the identity to the ledger. Existing signed-approval release stays as the second route.
- **Power on D-Bus:** a small service on the BMC publishes the model's power as a TotalPower sensor and `Control.Power.Cap`, read from the model by the Coordinator's existing poller (so Redfish `EnvironmentMetrics` shows `PowerWatts` and `PowerLimitWatts`).
- **Diagram:** `story → blocks → bench (QEMU BMCs, swtpm, model rack, power model) → probes (wire, D-Bus, journal, Redfish, QMP) → bundle → console`; unchanged from P08. New trace nodes in `docs/nodes.yaml`: `tpm`, `pending-marker`, `redfish-identity`, `power-sensors`, `soak-recorder`.
- New or changed interfaces: D-Bus `Sentinel.Coordinator1.ReleaseHoldAs(user, role, hold)`; Redfish OEM action; `pending-activation.json` file format (documented in an ADR); block manifests below.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| lifecycle/pending-activation-check | check | expect_marker, after_reboot | bmc.running → activation.resumed | prototype |
| trust/tpm-key-check | check | mode (sealed, tpm-removed, tpm-reset) | bmc.running → key.protected | prototype |
| fault/reset-device | fault | forget_eid, keep_bus | device.accelerator → device.reset | prototype |
| lifecycle/standby-first-update | system | image, order | peer.pair → standby.updated | prototype |
| core/hold-release-redfish | stimulus | user, role, hold | hold.open → hold.released | prototype |
| observe/metrics-vs-redfish | check | tolerance_pct, fields | metrics.ok → metrics.matches | prototype |
| scale/rack-holds | observe | satellites | rack.up → rack.holds.read | prototype |
| scale/satellite-restart | fault | n, wait_s | rack.up → rack.restored | prototype |
| observe/soak-record | observe | hours, interval_s, daemons | bmc.running → soak.recorded | prototype |
| observe/footprint | observe | image | image.built → footprint.recorded | prototype |
Existing blocks changed: `observe/metrics-check` (validators), `scale/rack-view` (recorded times), `fault/restore-lane` (time to traffic), `facility/power-model` (ramp limit).

## 6. Tasks in order
Each task is one commit with its own check; log errors in LOG.md as they happen.
**Stage A**
1. Re-verify and pin: kernel carries the mctp-i2c fixes? (`git log` on the VM checkout), `CONFIG_TCG_TIS_I2C`, tpm2 packages in the image, bmcweb 93147 versus patch 0007. — check: a table in LOG.md with the answer for each.
2. Bench side on the Mac: swtpm (after your OK), QEMU TPM device wiring, mctp-i2c-bridge reset command (Mac-built QEMU), power sensors service skeleton, validators in `make verify`. — check: unit tests; `qemu-local.sh` boots with a TPM visible in a scratch image.
3. Image batch s16 (default) and s16-hardened: kernel config/fixes, tpm2 packages, pending-activation units, power sensors service, bmcweb OEM action patch, sealed-key support in the Coordinator. One VM session, announced with estimate. — check: image boots; `make smoke`.
4. A1 F4: blocks, E31e. — check: E31e 3 of 3 (late activation after reboot is followed by attestation and health window).
5. A2 TPM key: ADR, blocks, E42. — check: E42 3 of 3 (no clear key file; ledger and permits verify across restarts; TPM reset or removal leads to a refusal and an alarm, not a silent new key).
6. A3 stall: instrumented failing runs, kernel backport if missing, decision. — check: `three-lane-failover` 10 runs with the bench retry disabled; the result is stated either way.
7. A4 reset device: E41b. — check: 3 of 3, with no `Remove`/`SetupEndpoint` from the bench after the reset.
8. A7 rack/monitoring: power on D-Bus, E40b, E24b, rack-holds, ramp limit, E41 time. — check: E40b values within tolerance of Redfish; E24b recorded times.
9. A5 E39b. — check: 3 of 3 with hold open throughout.
10. A6 identity: E32b. — check: 3 of 3 (release by a role-qualified Redfish user recorded with that identity; same-role and root-only D-Bus callers refused).
11. Stage A evidence run on a clean tree, `make test`, sanitizers, verifier review, VERIFY/REPORT part A. **STOP: you accept per item.**
**Stage B**
12. Presenter mode, `run --speed`, composer polish, remaining console screens (Playwright tests).
13. Three flagship stories, recorded and replayable.
14. Footprint (buildhistory) and CVE triage (VEX files, justifications).
15. Soak: start on the cloud host (announced, 24 h), repeat update/rollback cycles, stop and deallocate; recorder output saved.
16. Full regression on the final images (default and hardened), all stories, wire cross-check.
17. Final report, upstream status table, recording script, one-pager. **STOP.**
**Stage C**
18. Hardware validation kit, dry-run on the emulator; checklist. **STOP.**

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| F4 | E31e, 3 runs | after BMC reboot between pass 1 and 2 and a permitted activation: fresh trust session, post-update attestation and health window all run (3/3); marker removed afterwards | evidence/P09/ |
| TPM key | E42, 3 runs | no clear ledger key on disk; ledger/permit verify after restart; with TPM reset or removed, the Coordinator refuses to sign and raises an alarm (never creates a new key silently); wording states what it does not protect | evidence/P09/ |
| I²C stall | 10 runs of `three-lane-failover` without the bench retry | either 10/10 pass after a fix, or a documented cause with wire/dmesg evidence, or "not found" with the evidence list; kernel fix status stated | evidence/P09/, LOG |
| Hot-plug | E41b, 3 runs | device resets and forgets its EID; reports flow again within 60 s with no bench `Remove`/`SetupEndpoint`; time recorded | evidence/P09/ |
| E39b | story, 3 runs | standby updated and healthy, takeover within the E25 limit (20 s), hold open on the new active throughout, old active updated, no event lost | evidence/P09/ |
| Identity | E32b, 3 runs | release by a Redfish user with the required role is accepted and the ledger shows that user; same role as the causer refused; caller from a non-bmcweb unit refused | evidence/P09/ |
| Monitoring | E40b, 3 runs; `make verify` | exporter power and energy within 5 % of Redfish `PowerWatts` and the model's energy; promtool, OpenMetrics validator and prometheus_client accept the page | evidence/P09/ |
| Rack | E24b, 3 runs | satellite restarted and re-registered; listed within 60 s of registration and back within 120 s of restart (times recorded); satellite holds visible via prefixed LogEntries | evidence/P09/ |
| Flagships | 3 stories, 3 runs each | all steps pass; replay available in the console | evidence/P09/ |
| Soak | observe/soak-record | 24 h with N update/rollback cycles: no daemon restarts that are not injected, no OOM line, memory (PSS) growth per daemon below 5 % over the last 20 h, journal under its cap; any exceedance reported, not hidden | evidence/P09/soak/ |
| Footprint | observe/footprint | image size, per-package sizes, RAM and CPU at idle recorded for default and hardened | evidence/P09/ |
| CVE triage | sbom-cve-check | every CVSS 7+ advisory has a status (affected, not affected with justification, fixed by backport, under investigation); counts reported | docs/security/, evidence/P09/ |
| Regression | `bench/run-p09-evidence.sh` | all stories of P02-P09 pass on the final images; wire cross-check agrees | evidence/P09-regression/ |
| Tests | `make test`, `make cpp-sanitize`, `make shield`, console Playwright | all green | VERIFY.md |
| Report | link check script | every number in the final report resolves to a bundle path | docs/reports/ |
| Kit | dry run on the emulator | the kit's preflight and steps run end to end against the emulator and refuse to claim hardware results | docs/hardware-kit/ |

## 8. Demo story for this phase
Files: `stories/e31e-*.yaml`, `e32b-*`, `e39b-*`, `e40b-*`, `e41b-*`, `e42-*`, `e24b-*` plus three flagship stories:
1. **"The bad night, end to end"** (existing bad-night story, re-recorded): leak, hold, answer, ledger verified, witness.
2. **"Update under fire"**: a staged update, a BMC reboot in the middle (F4 fixed), a leak during the blind window, takeover by the standby, late activation followed by attestation.
3. **"Rack day"**: three BMCs in one view, power surge capped, the active BMC killed, takeover with the hold kept, monitoring page and carbon line.
The audience sees each step in plain words and engineering detail; banner on every screen: "emulated, not real hardware".

## 9. Documentation outputs
Block READMEs; ADRs (TPM key design, pending-activation marker, Redfish identity route, soak method, VEX method); glossary terms; `docs/upstream-status.md` rows (F4, mctp findings, identity); reuse-register rows and clean-room sources (QEMU TPM test, libtpms, swtpm, sbom-cve-check, OpenMetrics validator, bmcweb environment_metrics, Control v1_8_1) added in this planning step as "proposed"; final report; recording script; one-pager; hardware kit README.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| TPM path needs several image rebuilds (kernel config, driver binding, tpm2 packages) | medium | build once with everything in s16, test on a scratch image first; if the in-guest TPM does not come up, report the cause and keep the key in a file | 3 attempts |
| TPM sealed key still lives in RAM while in use; a root attacker can read it | certain | state it in every claim ("protects the key at rest, not from a running root process") | n/a |
| Identity: bmcweb runs as root, so a uid check cannot separate it from a root shell | certain | check the caller's systemd unit; label as a label against a hostile root, not a defence | n/a |
| Stall cause not found | high | report with the evidence list; keep the bench fix | 3 attempts / half a day |
| Kernel mctp-i2c fixes missing and backport conflicts | medium | backport the three small fixes; otherwise report | 1 day |
| E39b is bench-emulated (image swap by relaunch), not a real update | certain | label in block, story, report | n/a |
| Soak run on emulated timing finds little | medium | the soak still checks leaks and restarts; say what it cannot show | n/a |
| Soak cost ($4.6 for 24 h, $13.7 for 72 h on the 4-vCPU VM) exceeds the old $1.2 per phase cap | certain | needs your cap decision (Q3) | n/a |
| Timing flakes on the Mac (seen in P08) | medium | idle Mac during evidence, repeats reported, never hidden | n/a |
| Upstream moves (93800, 95483, mctp 2.8) | medium | re-check at Task 1; patches stay in `patches/` | n/a |
| Scope is large | high | stage stops; anything not finished is listed as not done, not left half-built | per stage |

## 11. Effort and cloud cost estimate
- Stage A: about 4-5 working days; one image-batch VM session of about 1.5-2 h (two images) ≈ $0.4, plus a second batch if the TPM or kernel needs it (≈ $0.4). Mac disk: swtpm state is small.
- Stage B: about 3 days; soak VM time 24 h ≈ $4.6 (72 h ≈ $13.7); footprint builds reuse the sstate cache (≈ 0.5 h).
- Stage C: about 1 day, Mac only.
- Total cloud estimate: about $6-7 with a 24 h soak. Spent so far in the project ≈ $5.6 of the $100 credit. The VM is deallocated now; I will announce each start and stop.

## 12. Questions for Nurul
1. **TPM design:** seal the existing Ed25519 key in the TPM (key format unchanged; key sits in RAM while the Coordinator runs) — recommended — or sign inside the TPM with ECDSA P-256 (key never leaves the TPM, but ledger, permit and checkpoint formats change)? And may I `brew install swtpm` (BSD-3-Clause, about a few MB)?
2. **Validators:** may I install `promtool` (Homebrew `prometheus`, Apache-2.0) and download the prometheus/OpenMetrics validator source (Apache-2.0) to build it? If no, `make verify` keeps only the Python parser and I say so in the report.
3. **Soak length and budget:** 24 h (about $4.6, recommended) or 72 h (about $13.7)? And the P09 cloud cap: I suggest raising it from $1.2 to $8.
4. **Hardware:** kit only (my default), or will you buy or borrow a board? If you want to buy: a used AST2500 board of the ASRock Rack e3c246d4i class (about USD 150-400, unverified) plus a flash clip and a switchable plug tests the process but not our exact AST2600 image; an AST2600 EVB is a quote-only purchase.
5. **Identity limits:** accept "caller must be the bmcweb unit" (not a defence against a hostile root) instead of running bmcweb as a non-root user (experimental upstream)?
6. **E39b label:** accept that the "update" is a bench image swap by relaunch, as in E34/E39?
7. **Ramp-rate limit** as our own OEM property, clearly labelled "not a Redfish standard"?
8. **Stages:** approve the whole plan with a stop and your per-item acceptance after each of A, B and C (recommended), or approve Stage A only now?
9. **Timeboxes:** stall hunt and TPM bring-up get 3 attempts each, then I report instead of grinding; OK?
10. **Console polish scope:** presenter mode, `run --speed`, composer polish and the four remaining screens listed in PHASES.md/BACKLOG; anything you want added or dropped?

## Amendment 2026-11-02 (Nurul's decisions in chat; recorded here because they change the approved plan)
- **Soak (row "Soak", deviation 22):** the 22 h soak of 2026-10-30/31 stays the record; no new soak with injected restarts only. Its growth check FAILED and is accepted as a finding (DECISIONS-2026-10-31.md).
- **Flagship "rack day" (B2, deviation 28):** two BMCs, not three.
- **Stage C kit (deviation 35):** keeps the operator's own off/on commands (ADR 0052); test_ac_cycles and lib/pdu are not reused.
- **Deviation 36:** closed as impossible by design (no software on the BMC can tell the emulator from a board); the kit refuses by flag, loopback and operator declaration.
- **Downloads approved:** OpenMetrics validator source (14) and DMTF Redfish-Service-Validator (37).
Everything else in deviations 11, 13-15, 17, 18, 23, 24, 27, 29-33 and 37 was worked as planned, with the open parts listed in DEVIATIONS.md (update 2026-11-02). Nothing was marked complete without a saved log.
