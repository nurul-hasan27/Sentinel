# P07a · Work on the five safety gaps, and the BMC self-update question (H1) — REPORT

**Classification: PROTOTYPE, demonstrated in the emulator only.** Test keys, an emulated device, QEMU, a model rack. Nothing here is real hardware. Wording rule: "demonstrated in the emulator", never "closed" or "met" until Nurul accepts the evidence. Real evidence and commands: [VERIFY.md](VERIFY.md); running record and every error: [LOG.md](LOG.md); where I left the approved plan: [DEVIATIONS.md](DEVIATIONS.md) (13 items).

## For a manager (plain words)
P07 showed a safe firmware update. An independent review then found five weak spots, and this phase worked on each, plus one new question: what happens while the BMC itself restarts.
1. **"Is this the file we meant to install?"** Before any byte moves, the BMC checks the package against a list signed by the release signer. Eight kinds of wrong list or file were refused with nothing sent (story E30). The check could be bypassed through five other ways of starting an update; after a change to the update agent those five routes were refused in the emulator with no byte sent (story E30a).
2. **"Can a restart switch the firmware behind the safety check's back?"** A forced reset, a power cycle, a BMC reboot and a damaged running copy all left the stored image untouched (E31a–d). In the emulator the device switches only with a short-lived permit for exactly that image, with one deliberate exception: self-repair back to a confirmed older image (E22c). Direct PLDM sessions, replayed and wrong-image permits are checked at unit-test level only.
3. **"Can one person release a safety hold by typing a name?"** No longer. Two different people with signed approvals in the roles of a signed roster are needed (E32).
4. **"Can a compromised BMC erase the evidence?"** A separate witness (an emulator on the Mac) keeps its own copy of the ledger and raises a lasting alarm if the ledger is cut, deleted, rewritten or re-keyed (E33). Silence alone is only shown as `silent`, which clears when the BMC returns; the lasting `heartbeat-lost` alarm (after 300 s) is unit-tested, not shown in a story.
5. **"What if the BMC's own firmware is bad?"** A bench-emulated fallback starts the other image after 300 s (E34): back in 374–399 s. This is not a real watchdog.
6. **The blind window.** When the BMC restarts for an update, nothing watches fans, pumps or leak sensors for about two minutes. In the emulated rack, a plain restart let the model rack reach 70 °C and the host lost its work, and a leak that started in the gap was never answered (E37). With preparation (the Coordinator decides, sets a safe fan duty, arms a host-side watchdog, notes where the cooling unit's event log has got, and reads everything afterwards) the rack stayed at 56–58 °C, the watchdog alarmed after about 31 s, and the leak was answered 3 s after the Coordinator was ready with nothing lost (E38, three of three). A damaged BMC image with a prepared rack was also safe for the whole 6-minute wait (E39, three of three).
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
| Tasks 1–10 (Part S) | built and demonstrated in the emulator; re-run after the independent review **on the final images s8 / s8-hardened**, all pass (evidence/P07a, VERIFY) |
| Task 7 TPM-held key (stretch) | **not achieved** (software TPM not installed without asking; kernel and image changes; the TPM signs ECDSA/RSA while the ledger uses Ed25519) |
| Task 11 thermal plant and host model | built, unit-tested, block `facility/thermal-plant` |
| Task 12 preparation and catch-up | built: `blindwindow.cpp` (11 unit tests), cooling-unit `/sim/events`, rule `leak-blocks-bmc-restart`; ADR 0039 |
| Task 13 `lifecycle/bmc-self-update`, E37–E39 | built; E37 (1 run), E38 (3/3), E39 (3/3) pass on s8; E39b peer BMC (stretch) **not built** |
| Task 14 regression | **99 stories passed on s8 / s8-hardened, `three-lane-failover` FAILED** (0 of 3 through the evidence runner on s8; direct runs on s8 pass about half the time with or without my clock fix, and the old P07 image passed 2 of 4: an unreliable story, I²C lane, P08) |
| Task 14 hardened smoke | on **s8-hardened**, pass |
| Task 14 tests | **not all pass**: `make test` has one old failing test (`test_shield_secrets`, OpenSSL on this Mac); C++ under ASan/UBSan 130 pass; `make shield` 7 pass; console 17 pass |
| Task 14 wire cross-check | tshark and our decoder agree on all 115,243 packets of the final and regression evidence (82,637 + 32,606), no empty capture |
| Fixed H1 numbers (s8) | E38 3/3: peak 55.7–57.7 °C (< 70), alarm 30.3–31.9 s (≤ 35), leak response 3 s (≤ 10), `events_lost` 0 (now counted from the cooling unit's log and the BMC ledger). E37: rack reached 70 °C (peak 86 °C), host work lost after 61.9 s, leak not answered, window 91.4 s (the plan's ≥ 90 s condition holds). E39: back in 370–394 s (≤ 600) |

## What the regression and the independent review found (real problems)
- Seven update stories failed because the emulated BMC's clock was two days behind the device's: fixed in the bench (the BMC clock is set after boot). A limit remains: permits assume the two clocks roughly agree.
- The posture check counted a short-lived client socket as an open door: it now needs a door to be open in three looks.
- The rollback re-update could hit "Unknown method StartUpdate" right after a device reset (a real timing weakness of the P07 rollback script): `start_update` now waits and retries up to 40 s; the story passes on s8.
- Review: eleven shield stories had booted the old P07 images; the runner now makes them follow the image under test and I checked every bundle's `env.json`.
- Review: "0 events lost" had not been measured; it is now counted, and the BMC ledger is saved in the H1 bundles.
- Review: some numbers and wording in my write-up were wrong (E34 numbers, a fit-error percentage, "closed", "lasting alarm"); corrected.

## Open items and what I need from Nurul
1. **`three-lane-failover` is unreliable** (about half of runs pass on every image I tried, including the old P07 image; my clock fix is not the cause). It belongs to the I²C lane work (P08); tell me if you want it looked at before accepting P07a.
2. Accept (or not) the evidence per item: Part S criteria 1–5, P07 deviation (f) (hardened lifecycle stories E35a–c), H1.
3. Finding F4 (a staged-update waiter is lost on a BMC reboot) is still open. `test_shield_secrets` is older than this phase.
4. Gates: the plan asks for Nurul's acceptance of Part S before H1, and E37's numbers to be reported before E38 starts. Both were handled in chat as "go ahead", without waiting (LOG.md); say if you want either re-opened.
5. D-014 stays: after the project is finished and shown to the manager, ask the OpenBMC security list; nothing was posted anywhere.
6. P07h stage R2 needs your own stage command; P07h A5 waits for your acceptance of H1.

## Cost
About 3.0 VM hours, ≈ $0.57 (cap 6 h / $1.2). The VM is deallocated.
