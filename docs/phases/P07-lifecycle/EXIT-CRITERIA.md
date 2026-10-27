# P07 · Classification, exit criteria for production, acceptance record (2026-10-22)

## Classification
**P07 is a PROTOTYPE** (emulated device and bench, test keys, emulated timings). It stays a prototype until every exit criterion below is met and signed off by Nurul. Passing the P07 stories is evidence for the demonstration, not production acceptance. Block labels already say prototype/built per block; the phase as a whole is a prototype.

## Exit criteria before production approval
Each criterion names what must be true, how it is checked, where (E = emulator, H = hardware), and its status. "Met" needs run evidence in a bundle, not a statement.

| # | Gap | Exit criterion (all must hold) | Verification | Where | Status |
|---|---|---|---|---|---|
| 1 | Pre-installation authenticity | A release list (package hash + version + device class, signed with the provisioning key, with expiry and a revocation list) is checked **before the first byte is sent**, by the gate and inside the update agent so a direct StartUpdate cannot skip it. An unsigned, wrongly signed, expired, revoked or modified package is refused with no byte sent and a ledger record. Downgrade below a signed minimum version is refused except through the signed rollback path. Key rotation is documented and tested. | stories for each refusal; unit tests; fuzz of the list parser; review of the agent patch | E then H | Not started |
| 2 | Activation through other reset paths | An inventory of every path that can reset, power-cycle or activate the device exists; each path is either (a) controllable only by the BMC and gated by the Coordinator, or (b) refused by the device unless the BMC presents a token for that image, or (c) explicitly accepted by the owner with a written reason. A test per path shows it cannot switch the bank without the gate (E: host-side reset, direct PLDM command, power cycle, GPIO line forced by root; H: the same on the board). | path inventory + one story per path | E then H | Not started; needs the target board design |
| 3 | Authenticated, auditable hold release | A release is made through an authenticated account (Redfish account and role), recorded by the service with that identity (not typed), requires a different role than the one that caused the hold, and is refused for root-only D-Bus callers who are not the service. A root-level bypass (editing rules, the golden copy, the healer, the gate, the key) is either prevented (read-only, measured, signed) or detected and alarmed by something off the BMC. | stories: release by wrong role refused, release by right role recorded with identity; tamper tests on each bypass | E then H | Not started |
| 4 | Ledger checkpoints and key protection | Signed checkpoints leave the BMC at a fixed interval to a store the BMC cannot rewrite; a missing, reset or truncated ledger raises an alarm; the signing key is held in hardware (TPM or secure element) or, in the emulator, behind a documented stand-in with the same interface; key rotation and loss are tested. | stories E27 family extended to "attacker with root deletes everything"; hardware key test | E then H | Not started |
| 5 | BMC firmware recovery | A recovery procedure exists and is rehearsed: BMC image update with signature enforced in field mode, dual-bank (or equivalent) with automatic fallback after a failed boot, a corrupted-image boot test, and a documented out-of-band reflash with an external programmer. Time to recover is measured. | hardware test report; QEMU only for the parts QEMU can model | H (E partial) | Not started; QEMU cannot swap banks |
| 6 | Hardware validation | A signed test report on real hardware covers: power loss and brown-out at each update phase; rollback and recovery mode; every reset path of criterion 2; leak/cooling interlock behaviour on a real loop with a safety review; update duration over the real link with the real image size (like-for-like staged vs one-step, device unavailable time, total duration); repeated update/rollback soak; negative tests and a security review. | hardware test plan (section 5 of REVIEW-ANSWERS.md) executed and signed | H | Not started |

Emulator-based follow-ups the owner supports (they raise confidence and do not replace hardware): signed release list and its tests (1, E part); throttled-lane like-for-like timing with a realistic image size (6, timing part); authenticated release through Redfish accounts, off-box ledger checkpoints and a key stand-in (3, 4, E part); reset-path inventory and per-path tests in the emulator (2, E part). Per the phase rules these need a plan and your approval before work starts; they are not started.

## E23 / E23b: original and revised results (nothing deleted)
| Item | Original criterion (PLAN section 7, approved) | Revised wording | Results kept in evidence | Rationale | Sign-off |
|---|---|---|---|---|---|
| E23 health window | "unhealthy new firmware => rollback inside window + 10 s; 3/3 runs" | "decision to roll back <= 20 s after the hang; restoration verified in about a minute; 3/3 runs" | first batch: decision 16.9 / 20.1 / 19.0 s, restored 59 / 66 / 66 s after the hang; final run: decision 18.4 / 16.4 / 18.7 s, restored 60 / 63 / 61 s (evidence/P07/final/e23-health-window{,-r2,-r3}; earlier bundles are in git history, commit 5abb728) | the original wording did not say what ends the clock; deciding is quick, restoring includes a reset into recovery mode, a transfer and a fresh trust session, which the original did not foresee | **accepted (two-part wording) by Nurul in chat, 2026-10-22; a hard limit on full restoration can be added in P07a if wanted** |
| E23b self-heal | "killed Coordinator back in <= 10 s with ledger continuity" | unchanged criterion; reported as met in the final run, not guaranteed | first batch 11.4 s (not met), final run 8.7 s (met) | the time includes systemd restart (2 s), start-up and the story's 2 s polling; shown honestly in both runs | **accepted for the prototype by Nurul in chat, 2026-10-22; not guaranteed; production needs 10+ runs with the worst case reported** |

## Deviation register
| # | Deviation | Rationale (short) | Sign-off |
|---|---|---|---|
| a | E23 / E23b wording above | see table | accepted by Nurul in chat, 2026-10-22 |
| b | Health window is a shell program, not part of the Coordinator | plan's risk table allowed a split; ADR 0030 | accepted by Nurul in chat, 2026-10-22 |
| c | Added scope: BMC-driven device reset (GPIO), recovery mode, task watcher + CancelUpdate, explicit rollback rule, single-use rollback announcement | needed to make staged activation and rollback of a hung device work and to answer the independent review | accepted by Nurul in chat, 2026-10-22 |
| d | Redfish upload route (stretch) not done | no effect on the criteria | accepted by Nurul in chat, 2026-10-22 |
| e | Regression: E05c test-step fix and flagship rerun | both failing bundles kept (evidence/P07-e05c-before-fix, P07-flagship-before-rerun) | accepted by Nurul in chat, 2026-10-22 |
| f | Hardened image lifecycle coverage (below) | below | **Accepted by Nurul in chat, 2026-10-27**, on the evidence of E35a-c on the hardened image (P07a task 9); earlier: not accepted as is (2026-10-22) |
| g | Timings are emulated | stated everywhere; real numbers are criterion 6 | accepted by Nurul in chat, 2026-10-22 |
Nothing in this register is treated as accepted until you say so per item. PLAN.md is untouched.

## Hardened image: lifecycle coverage
Today the hardened image was exercised with the five P06 hardened stories (first login, posture 85/100, bad image, IPMI, route sweep) on the final images, which shows the lifecycle additions did not open a door; the lifecycle stories themselves (E20-E23c) ran on the default image only, because the hardened image refuses SSH until the factory password is changed and the stories drive the BMC over SSH.
- **Proposed formal acceptance with justification:** the lifecycle units, scripts, rules and golden copy are identical on both images (same layer, same recipe; the hardened variant differs by the PAM change, the expired root password, the removed IPMI package and signature enforcement). The posture score and route sweep are unchanged.
- **Closing it properly (small emulator task):** add a first-login step to the lifecycle stories (the P06 block exists) and run E20b, E22b and E23b on the hardened image. Effort: about half a day of Mac time, no VM build. Recommended as the first of the emulator follow-ups; until then the coverage gap stays listed here.

## What will be asked at each follow-up
Every follow-up above gets a short plan with measurable exit tests, your approval, run evidence from a clean tree, and an update of this table (status Not started -> Met only with evidence).

## Status after P07a Part S (appended 2026-10-23; the table above is the P07 baseline and is not changed)
Wording: "demonstrated in the emulator" is not "Met"; a criterion becomes Met only when Nurul accepts the evidence. Evidence is in `evidence/P07a/final/` and docs/phases/P07a-closure-and-bmc-update/VERIFY.md.
| # | Gap | State after Part S | What only hardware or operations can settle |
|---|---|---|---|
| 1 | Pre-installation authenticity | demonstrated in the emulator: signed release list, eight wrong forms refused with no byte sent (E30), five bypassing update routes refused with no byte sent after the pldm change (E30a), freshness rule, parser fuzz | custody and rotation of the release key, root of trust for its public key on the BMC |
| 2 | Activation through other reset paths | demonstrated as a design demonstration: permit bound to the exact image, checked again at use, discarded by a failed transfer; forced reset line, power cycle, BMC reboot and damaged running bank leave the stored image untouched (E31a-d); direct PLDM session and replay at unit level only | who owns the reset wiring on the board, a real device's own policy, in-band and physical routes |
| 3 | Authenticated, auditable hold release | demonstrated in the emulator with a different design from the criterion's wording: signed approvals from different people in the roles of a signed roster, bound to the hold, the ledger entry and this BMC, short-lived (E32); Redfish-account identity and refusal of root-only D-Bus callers are NOT implemented (waits for the upstream identity work); no break-glass path | approver key custody, identity proofing, revocation of a person, break-glass design |
| 4 | Ledger checkpoints and key protection | demonstrated in the emulator: off-box witness with its own copy, lasting alarms for cut, deleted, rewritten and re-keyed ledgers (E33; the lasting lost-heartbeat alarm is unit-tested only, E33 shows `silent`, which clears); the ledger key is still a file (TPM stretch not achieved) | key held in a TPM or secure element (and Ed25519 vs the TPM's ECDSA/RSA), an independent witness machine |
| 5 | BMC firmware recovery | bench-emulated fallback only (E34): 3 of 3 recovered in 362-386 s on the final image; NOT a hardware watchdog, boot-source switch, secure boot or flash-programmer recovery | everything real |
| 6 | Hardware validation | not started; emulated timing comparison only (E36, with a labelled model) | all of it |
P07 deviation (f), hardened-image lifecycle coverage: evidence offered (E35a-c); Nurul decides.

## Blind window of a BMC restart (P07a H1; appended 2026-10-25; not one of the six criteria)
Demonstrated in the emulator against a MODEL rack (fixed numbers, PLAN section 4): the classic restart lets the rack reach 70 C and the host stop its work, and a leak that starts during the window is never answered (E37); the prepared restart keeps the rack at 56-59 C, the host watchdog alarms after about 31 s, and the leak is answered 3-4 s after the Coordinator is ready with no event lost (E38, 3 of 3; its power-off request needed a ledgered retry each time because the state manager is not up yet); a damaged BMC image with a prepared rack falls back in 362-371 s with the rack safe (E39, 3 of 3). It does not show what real fans do during a real reset, and the restart is a reboot of the same image, not a real update (DEVIATIONS 13).

## Owner decisions on the P07a evidence (Nurul, in chat, 2026-10-27)
Wording stays "demonstrated in the emulator": none of these is a production claim. Evidence and numbers: docs/phases/P07a-closure-and-bmc-update/VERIFY.md and REPORT.md.
| Item | Decision | Reason given |
|---|---|---|
| 1. Signed release list | **Accepted** | invalid firmware packages are rejected before reaching the device |
| 2. Restart bypass prevention | **Accepted** | the permit mechanism is demonstrated in the emulator, with unit-level and root-access limitations |
| 3. Two-person safety approval | **Accepted** | two authorized people must approve; Redfish identity and other required controls are not implemented |
| 4. Independent evidence witness | **Accepted (witness only)** | tampering detection works in the demonstrated scenarios; TPM-backed key protection is not achieved |
| 5. BMC firmware recovery | **Accepted (emulator only)** | recovery meets the timing target in three runs; real hardware recovery is untested |
| 6. Hardware validation | **Rejected** | no real-hardware validation has been performed; stays Not started |
| P07 deviation (f): lifecycle stories on the hardened image | **Accepted** | the specified lifecycle scenarios pass on the hardened image |
| H1: BMC restart blind window | **Accepted (demonstration only)** | preparation and catch-up logic work in the model; real cooling behaviour remains unverified |
Still open after these decisions: criterion 6 (hardware), the TPM-held key, Redfish-account identity and root-only D-Bus refusal for hold release, real BMC-recovery hardware, finding F4, the cause inside mctpd of the I2C lane stall, and the peer-BMC story (E39b). Closing the phase (tag `phase-07a-done`) is Nurul's own step.
