# P07 · Lifecycle (L1–L7) — REPORT

**Classification: PROTOTYPE (emulated, test keys).** Not production ready. Exit criteria for production: EXIT-CRITERIA.md. Written answers to the owner's review questions: REVIEW-ANSWERS.md.

## For a manager (plain words)
Updating firmware is when things go wrong: a bad file, a bad moment (a leak), or a good-looking file that behaves badly. This phase makes the emulated rack update an accelerator's firmware safely, and shows every step.
- **Two banks.** The accelerator keeps two copies of its firmware. A new one is written into the spare bank and checked there; the running one is never half-written. A power cut in the middle, a flipped bit or a damaged spare copy leave the running firmware alone (four faults tried, all handled).
- **Staged or one-step.** A staged update copies the firmware while the device keeps working and switches later, on the BMC's command. Measured on the emulated bench: the device had to be out of service for about **3 s** (staged) against **9–42 s** (one-step, three runs) — the saving is the transfer; on a real management link a transfer takes minutes, so the real saving is larger. The 3 s restart itself is the same.
- **"May I?"** Before any firmware is sent, a gate asks the Safety Coordinator. With a critical leak open the update was refused before a single byte was sent, staging was still allowed, and the reset that would switch the device was refused until the leak was cleared and a named person released the hold. A quarantined device cannot be updated at all.
- **Prove it again.** After the restart the device is checked from scratch against signed known-good values *for the version we installed*. Firmware that looked fine but was not the one we meant to install (valid package, wrong fingerprints) was quarantined and the old firmware put back by the BMC itself. Two holds then make a person look.
- **Trial period.** For 30 s after new firmware starts the BMC watches it. Firmware that passed every check and then hung was noticed within about 20 s (decision 16–19 s after the hang), the hung device was reset into a recovery mode, the old firmware was put back through the normal update path, and checked again: 3 of 3 runs. Healthy firmware was confirmed: 3 of 3 runs.
- **The BMC repairs itself (prototype).** A killed or stopped Safety Coordinator comes back; a damaged rule file or a damaged signed-values file is restored from a read-only golden copy made when the image was built, and each repair is in the evidence ledger (only paths and fingerprints). The evidence ledger itself is never repaired.
- **Research.** A "soft" BMC reboot (user space only) kept the web interface dark for about 67 s against 103 s for a full reboot (emulated). Kernel live-patching does not exist for this 32-bit ARM BMC, so nothing is "hitless".

Honest gaps: everything is emulated and uses test keys; the BMC's own flash image is not updated here (QEMU cannot swap flash banks); packages carry no signature of their own at our pin — the proof comes from the re-check afterwards; the device-reset line is an emulated pin.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| L1 update agent (BMC side) | reused: pldmd `fw-update` (merged); we found its limits at our pin (package header format 1 only; updates go to the component object; its cancel request after a failed verify goes to a wrong endpoint, private note) | pldm 71b1b2b675 |
| L1 firmware device (accelerator side) | reused libpldm `pldm_fd` through a small C shim + two banks, recovery mode, fault injection (new) | emulators/accelerator, ADR 0028 |
| L2 staged update | integrated: pldm Gerrit 93800 (Intel) carried as a patch, three hunks moved by hand; BMC-driven device reset (new) | patches/pldm/0003, ADR 0029 |
| L3 safety gate | reused the merged `PreUpdateTarget`/`PostUpdateTarget` hook; gate unit, new Coordinator actions `firmware.stage` / `firmware.rollback`, hold after a rollback (new) | meta-sentinel/sentinel-lifecycle, daemons/sentinel-coordinator |
| L4 health window + rollback | new (nothing upstream, checked 2026-10-22); rollback is an ordinary update | ADR 0030 |
| L5 post-update attestation | integrated: P04 trust plane + signed known-good values per firmware version (new), fresh trust session after the restart | ADR 0029, refvals.d |
| L6 self-healing | prototype: restart policy reused; golden copy + healer + drift record new; ledger never repaired | ADR 0031 |
| L7 hitless | research: measured full vs soft reboot; kernel live-patching not available on 32-bit ARM | ADR 0032 |
| Blocks | new: lifecycle/{stage-update, activate, post-update-attest, rollback-check, device-state, heal-check, dark-time}, fault/corrupt-image; changed: trust/attach-device (firmware option), core/enforcement-check (waits for the host state manager) | blocks/ |
| Console | new lifecycle panel (milestones, banks before/after, out-of-service time), tested on a recorded real run | console/ |

## Evidence
VERIFY.md: P07 stories 14 of 14 (E20b and E23 three times each), hardened smoke 5 of 5 (posture 85/100 as before), regression of the older stories 40 of 40 (after one test-step fix and one rerun of a latency miss), Python, C++ under sanitizers, console and the wire cross-check with zero disagreements (numbers in VERIFY.md). Images: default 98a9480b1c39, hardened 6c1f57fe73ae, built from commit 3ceb6c0 after the independent review. Bundles: evidence/P07, evidence/P07-hardened, evidence/P07-regression, evidence/P07-e05c-fixed, evidence/P07-e05c-before-fix.

## What it took
Reading the open-source pieces before trusting them paid off, and so did running the real update agent early. (1) The plan assumed pldm's staged-update change would apply; it needed three hunks moved by hand. (2) The agent refused my first package: at our pin it reads packages with a legacy decoder that accepts only header format 1. (3) It then refused the device-level object: updates must go to the component object. (4) My first gate refused everything because I parsed a busctl reply wrongly; script-level tests with stub commands came out of that. (5) My healer restarted a service during start-up and broke the device re-check; it now waits and looks twice. (6) A hung firmware cannot receive its own rollback: recovery mode was added. (7) A boot-confirmation timer counted a hung device as healthy (inverted comparison) and the rollback ran into the same hung firmware. (8) A rollback's own post-update check started a second health window which rolled back again when a person released a hold; windows now ignore their own rollback and count only trouble holds. (9) The very first reset pulse after boot was lost because QEMU's GPIO model ignores a data write while the pin is still an input. (10) After a failed verify the agent's own cancel request goes to a wrong endpoint, leaving the device in update mode; the BMC now cancels it. (11) A regression story step failed 2 of the first 4 runs on the new image when it ran before the host state manager existed (the previous image passed 4 of 4: its story ran later in the boot).

## Deviations from the plan
Listed in VERIFY.md (thirteen items). Three of them change the approved plan and need your decision (below). The ones that matter: no BMC-image A/B (agreed in question 1); a BMC-driven device reset and a recovery mode were added; the Redfish upload stretch was not done; the lifecycle stories ran on the default image only (the hardened image refuses SSH until the factory password changes).

## Known limits and honest labels
- Emulated device and bench; test keys; timings from QEMU on a laptop (ratios, not hardware numbers). On a real link the transfer takes minutes, so staging saves more than shown.
- **No signature on the packages** at our pin (pldm's decoder reads format 1 only, which has none): the authenticity of new firmware rests on the re-check afterwards against signed known-good values. A signed release list checked by the gate is a candidate for a later phase.
- The reset line is an emulated pin; on real hardware the board design decides what a reset does.
- Healing is limited to Sentinel's own services and files; a root compromise can switch the healer off; the BMC image cannot be repaired here.
- A fresh trust session restarts `spdmd`, which re-attests every SPDM device on the BMC.
- The gate knows the requested apply time, not what a package does: a staging request whose package activates itself would switch the device; this is detected afterwards and checked as an activation, not prevented. Activation of staged firmware is gated through the BMC's reset path only; any other reset of the device switches it and is noticed afterwards (firmware drift record). A rollback is allowed even during a leak or quarantine (explicit rule `rollback-always-allowed`): undoing a bad update always wins.
- "Out of service 9-42 s vs 3 s" is a definition (committed to the update from the first byte, against only the reset), not measured unavailability: the device keeps answering during a transfer. The stories use a deliberately small transfer size (64 bytes per request, to make the transfer take many round trips); with the default size the transfer takes 0.4 s.
- Records in the ledger can be written by any root process (types fixed, caller not recorded); the "named person" who releases a hold is free text.
- Two things are not fixed: the I²C three-lane failover flakiness from P05/P06 (it passed this time, still flaky; P08), and the update manager abort (private, unchanged).
- Private, not published (D-014): the pldm failure-path note (`docs/private/pldm-fwupdate-failure-path.md`). Nothing was posted upstream.

## Next phase preview
P08 (Scale and power): aggregation across satellite BMCs, failover prototype, OpenMetrics exporter, surge capping, carbon report. The I²C re-discovery work waits there.

## Decisions for Nurul (the plan is approved and unchanged; these are differences it did not foresee)
1. **Restated criterion.** E23 "rollback inside window + 10 s" became "decision <= 20 s after the hang, restoration verified in about a minute"; E23b "back in <= 10 s" was met in the final run (8.7 s) but not in an earlier one (11.4 s). Accept the first, or tell me to amend PLAN.md and ask for a new approval.
2. **Where the health window lives.** The plan put it in the Coordinator; it is a shell program under systemd with the Coordinator holding the facts (ADR 0030; the plan's risk table allowed splitting it). Accept, or ask for a C++ version.
3. **Added scope:** a BMC-driven device reset (GPIO), a recovery mode for hung firmware, a task watcher that cancels a failed update on the device, an explicit rollback rule.
4. **Evidence housekeeping:** raw pldmd log lines about the failure-path oddity are in tracked evidence (evidence/P07/final/e22-corrupt-image/journal.jsonl); the repo is private, scrub before it is ever public. The P06 evidence folders (about 360 MB) were never committed; say if you want them in git.
