# P07a · Work on the five safety gaps, and the BMC self-update question (H1) — REPORT

**Classification: PROTOTYPE, demonstrated in the emulator only.** Test keys, an emulated device, QEMU, a model rack. Nothing here is real hardware. Wording rule: "demonstrated in the emulator", never "closed" or "met" until Nurul accepts the evidence. Real evidence and commands: [VERIFY.md](VERIFY.md); running record and every error: [LOG.md](LOG.md); where I left the approved plan: [DEVIATIONS.md](DEVIATIONS.md) (15 items).

## For a manager (plain words)
P07 showed a safe firmware update. An independent review then found five weak spots, and this phase worked on each, plus one new question: what happens while the BMC itself restarts.
1. **"Is this the file we meant to install?"** Before any byte moves, the BMC checks the package against a list signed by the release signer. Eight kinds of wrong list or file were refused with nothing sent (story E30). The check could be bypassed through five other ways of starting an update; after a change to the update agent those five routes were refused in the emulator with no byte sent (story E30a).
2. **"Can a restart switch the firmware behind the safety check's back?"** A forced reset, a power cycle, a BMC reboot and a damaged running copy all left the stored image untouched (E31a–d). In the emulator the device switches only with a short-lived permit for exactly that image, with one deliberate exception: self-repair back to a confirmed older image (E22c). Direct PLDM sessions, replayed and wrong-image permits are checked at unit-test level only.
3. **"Can one person release a safety hold by typing a name?"** No longer. Two different people with signed approvals in the roles of a signed roster are needed (E32).
4. **"Can a compromised BMC erase the evidence?"** A separate witness (an emulator on the Mac) keeps its own copy of the ledger and raises a lasting alarm if the ledger is cut, deleted, rewritten or re-keyed (E33). Silence alone is only shown as `silent`, which clears when the BMC returns; the lasting `heartbeat-lost` alarm (after 300 s) is unit-tested, not shown in a story.
5. **"What if the BMC's own firmware is bad?"** A bench-emulated fallback starts the other image after 300 s (E34): back in 362–386 s. This is not a real watchdog.
6. **The blind window.** When the BMC restarts for an update, nothing watches fans, pumps or leak sensors for about two minutes. In the emulated rack, a plain restart let the model rack reach 70 °C and the host lost its work, and a leak that started in the gap was never answered (E37). With preparation (the Coordinator decides, sets a safe fan duty, arms a host-side watchdog, notes where the cooling unit's event log has got, and reads everything afterwards) the rack stayed at 56–59 °C, the watchdog alarmed after about 31 s, and the leak was answered (valve closed, hold set) 3–4 s after the Coordinator was ready with nothing lost (E38, three of three; the power-off request needed a retry because the state manager comes up late). A damaged BMC image with a prepared rack was also safe for the whole 6-minute wait (E39, three of three).
7. **Timing.** Staged against one-step updates, with a throttled link: the staged window is the reset only (3 s, a configured value), while the one-step window grows with the image (E36, with a labelled straight-line model).

## What this does not show (carried into every use of these results)
- Root on the BMC can still stop the gate, the Coordinator or the witness sender, and can obtain permits and approvals from keys it can read. The protections raise alarms and leave off-box evidence; they do not stop root. Stopping root needs hardware: measured boot, key custody in a TPM or secure element (the TPM stretch was **not achieved**).
- The device-side permit is a design demonstration inside our own pretend device. Permit lifetimes assume the device and BMC clocks roughly agree (found in the regression; threat model T8).
- Fan, pump and temperature behaviour during a real BMC reset is **unverified**; the rack is our model with fixed numbers. The restart in H1 is a reboot of the same image, not a real update, and not a test of the real update manager (blocked by decision D-014).
- BMC recovery (E34, E39) is a bench relaunch of the emulator, not a hardware watchdog, boot-source switch, secure boot or flash recovery.
- Leak lines that are only momentary signals on the BMC's own GPIO are not part of the catch-up; only the cooling unit's persistent event log is.
- All timings are emulated (TCG). Real hardware validation (criterion 6) is not started. Key custody, ceremony and rotation are not exercised.

## Results against the plan
| Plan item | Result |
|---|---|
| Tasks 1–10 (Part S) | built and demonstrated in the emulator; re-run after the independent reviews **on the final images s10 / s10-hardened**, all pass, except Task 10 (timing E36a-d), which was not repeated and stays on image s5 (evidence/P07a, VERIFY) |
| Task 7 TPM-held key (stretch) | **not achieved** (software TPM not installed without asking; kernel and image changes; the TPM signs ECDSA/RSA while the ledger uses Ed25519) |
| Task 11 thermal plant and host model | built, unit-tested, block `facility/thermal-plant` |
| Task 12 preparation and catch-up | built: `blindwindow.cpp` (11 unit tests), cooling-unit `/sim/events`, rule `leak-blocks-bmc-restart`, ledgered power-off retries; ADR 0039 |
| Task 13 `lifecycle/bmc-self-update`, E37–E39 | built; E37 (1 run), E38 (3/3), E39 (3/3) pass on s10; E39b peer BMC (stretch) **not built** |
| Task 14 regression | 129 passing runs on the s10 images in the log (including the lane stories re-run after the bench fix, all pass); `three-lane-failover` passes (3 of 3 evidence runs, 12 of 12 direct) after the bench fix described below; `e22c` failed once for a harness read that is now fixed |
| Task 14 hardened smoke | on **s10-hardened**, pass |
| Task 14 tests | all pass: `make test` 496 passed, 0 failed (the one old failing test was a Mac-only OpenSSL problem, now fixed with a plain-Python SHA-crypt checked against the specification's vectors); C++ under ASan/UBSan 130 pass; `make shield` 7 pass; console 18 pass |
| Task 14 wire cross-check | tshark and our decoder agree on all 116,589 packets of the final and regression evidence (82,637 + 33,952, after the lane bring-up fix), no empty capture |
| Fixed H1 numbers (s10) | E38 3/3: peak 55.8–59.1 °C (< 70), alarm 30.6–31.1 s (≤ 35), leak answered 3 s after ready (≤ 10), `events_lost` 0. **Caveat found by the second review:** the power-off request failed on the first try in all runs (the state manager is not yet on the bus after a restart) and the Coordinator's ledgered retry delivered it on try 3. E37: rack reached 70 °C (peak 135 °C in the model), host work lost after 62 s, leak not answered, window 210 s (≥ 90 s condition holds). E39: back in 362–371 s (≤ 600) |

## What the regression and the independent reviews found (real problems)
- `three-lane-failover` failed in about half of runs from the first P07a runs on: the bench's I²C lane bring-up accepted a half-finished set-up (the BMC's mctpd stops after assigning the address). Found with the wire capture, fixed in the bench (check, forget the endpoint, ask again); the cause inside mctpd or the emulated I²C controller is not known and not fixed.
- Seven update stories failed because the emulated BMC's clock was days behind the device's: fixed in the bench. A limit remains: permits assume the two clocks roughly agree.
- The posture check counted a short-lived client socket as an open door: it now needs a door to be open in three looks.
- The rollback re-update could hit "Unknown method StartUpdate" right after a device reset (a timing weakness of the P07 rollback script): it now waits and retries up to 40 s.
- First review: eleven shield stories had booted the old P07 images; "0 events lost" had not been measured; some numbers and wording in my write-up were wrong. All corrected.
- Second review: after a prepared restart the Coordinator's power-off request failed because the state manager was not on the bus yet; now answered at once (valve, hold) with ledgered retries. The harness read of a half-written ledger line was found by the final run and fixed.

## Decisions recorded (Nurul, chat, 2026-10-27)
Accepted as demonstrated in the emulator: criteria 1, 2, 3 (without Redfish identity and the other missing controls), 4 (witness only), 5 (emulator only), P07 deviation (f), and H1 (demonstration only). Criterion 6 (hardware validation) rejected: it stays not started. Table with his reasons: docs/phases/P07-lifecycle/EXIT-CRITERIA.md, last section.

## Open items and what I need from Nurul
1. **`three-lane-failover` is explained and fixed in the test bench**: about half of all I²C lane bring-ups on this emulator stall (the BMC's mctpd gives the device an address and then asks nothing more), and the bench did not notice. The bench now checks and redoes the setup; 3 of 3 evidence runs and 12 of 12 direct runs pass, and the five other lane stories pass. Why mctpd stalls is not known and is not fixed (it is not caused by P07a: the old image has it too). It matters for P08 (I²C lane work).
2. Accept (or not) the evidence per item: Part S criteria 1–5, P07 deviation (f) (hardened lifecycle stories E35a–c), H1.
3. Finding F4 (a staged-update waiter is lost on a BMC reboot) is still open. 
4. Gates: the plan asks for Nurul's acceptance of Part S before H1, and E37's numbers to be reported before E38 starts. Both were handled in chat as "go ahead", without waiting (LOG.md); say if you want either re-opened.
5. D-014 stays: after the project is finished and shown to the manager, ask the OpenBMC security list; nothing was posted anywhere.
6. P07h stage R2 needs your own stage command; P07h A5 waits for your acceptance of H1.

## Demo material
- Console: `make console-build && make console`, then the **Blind window** screen (`#/blind`): E37 and E38 side by side with the rack temperature drawn from each run's own recorded curve (`thermal.json` in the bundle); the single-run panel shows the same chart. Playwright tests cover both (18 pass; one unrelated test was flaky once).
- Runbook with the run order, commands and the questions to expect: `docs/DEMO-P07a.md`.
- One-page manager summary (private link, shared only by its owner): https://claude.ai/artifact/UZc5DfeTGVtaijhCowH5FS

## Cost
About 4.8 VM hours, ≈ $0.93 (cap 6 h / $1.2). The VM is deallocated.
