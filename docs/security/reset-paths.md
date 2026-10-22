# Reset and activation paths of the emulated accelerator (P07a task 1, revised after independent review)

Plain English: a staged firmware only runs after the device restarts. This page lists **every way the device can restart or switch firmware that exists in our emulator**, who can trigger it, and whether the Safety Coordinator is asked first. It is the checklist for exit criterion 2 and the base for story E31. It started as a reading of our own code (commit af640fa), was checked by an independent reviewer subagent (15 findings, addressed), and section A2 records what has since been run in the emulator. The [reading] labels in the table of section A are the original readings; the results are in A2. Emulated, not real hardware.

Why it matters: in the emulator any start-up that is allowed to activate a pending image switches the bank (`banks.boot(activate_pending=True)`, emulators/accelerator/banks.py:109-116), and a damaged active bank makes *any* start-up switch to the other bank (banks.py:117-121). A switch the gate never saw is an update the gate never saw.

## A. Paths that start a restart or a switch
| # | Path | Who can trigger | Code | Does the Coordinator decide? | Switches firmware? | Status |
|---|---|---|---|---|---|---|
| P1 | **One-step update (Immediate):** pldmd finishes the transfer and sends ActivateFirmware; an image without the "needs reset" flag switches at once | whoever starts the update (Redfish, `pldmd fw-update`, D-Bus) | fd.py:106-115 then device.py:214-215; pldmd ignores the apply time and always sends ActivateFirmware (reviewer: bench/.cache/pldm-src/fw-update/update.cpp:12, device_updater.cpp:943) | gate asks `firmware.activate` when the apply time is not OnReset (sentinel-update-gate:11-12) | yes | [reading] |
| **P1b** | **Staged label, immediate effect (new finding F1):** the caller sets apply time OnReset, so the gate asks only `firmware.stage`; if the image lacks the needs-reset flag, the device still switches at once | the person starting the update chooses the weaker question | sentinel-update-gate:11; fd.py:110-115 | **only `firmware.stage`** | **yes** | **gap [reading]**; E31 proves it; fix in task 3/4 |
| P2 | **Second pass of a staged update:** the `lifecycle/activate` block runs `sentinel-device-reset` over SSH; it asks `firmware.activate` and pulses the reset line | anyone with an SSH shell on the BMC (the script is not restricted to the gate) | blocks/lifecycle/activate/block.py:14; sentinel-device-reset:9-14; bench.py:322-346 | yes (the script asks) | yes | [reading]; E20 exercises it (bundle to be linked from E31) |
| P3 | **Rollback:** `sentinel-update-window` asks `firmware.rollback`, then re-updates with the stored package (Immediate); a hung device is first reset by pulsing the line (recovery mode) | the health-window program | sentinel-update-window:44, :50, :53; the single-use marker is consumed later by the gate for the re-update (lifecycle.sh:108-113) | yes (`firmware.rollback`) | yes (back to the old image) | [reading] |
| **P4** | **Reset line driven directly by anything with root** (`gpioset` on the same line); the bench watcher restarts the device | any root process | bench.py:322-346 | **no** | yes if an image is pending | **gap [reading]**; E31 |
| **P5** | **A PLDM update session run by another BMC process** (`pldmtool`, raw MCTP). libpldm only accepts requests from the address that opened the session and refuses ActivateFirmware outside the ready-to-transfer state (reviewer: libpldm fd.c:1319-1324, :766), so a stray ActivateFirmware alone fails; but a whole fresh session from another process works because all BMC processes share one MCTP address. Our own scripts already talk to the device directly (sentinel-update-task-watch:27, lifecycle.sh:48,51) | any root process | device.py:133-139 has no sender check of its own | **no** | yes (a full session writes and activates) | **gap [reading]**; the reviewer's copy of libpldm is a fuzz cache: check it matches the pin before relying on the line numbers |
| P6 | **Self-heal at start-up:** if the active bank fails its check, any start-up (also one with `activate_pending=False`) switches to the other bank, which may hold an unapproved or older image, and clears the pending flag | a corrupted active bank, e.g. from a bad write or deliberate damage | banks.py:117-121 | **no** | **yes** | **gap [reading]**; E31 and a token-policy decision (see C) |
| P7 | **Hung new firmware:** a hung image still passes its integrity check, so the next start-up boots the *same* bank in recovery mode (it answers firmware updates only); the old package is then re-installed by the rollback | the new firmware itself | banks.py:122-129; device.py:231-232; tests/test_device_firmware.py:75-92 | rollback decides (P3) | not by itself | [reading] |
| P8 | **Power cut during a transfer (fault injection)** | the bench (`fault/corrupt-image`) | device.py:198-212; the transfer and the pending flag are cleared by banks.py:76-77 and power_loss | no | no on its own (but see P6 if the active bank is also damaged) | by design, **[reading]**, never run with a damaged active bank |
| P9 | BMC restart or reboot: does it reset the device? | BMC | not modelled as a device reset | no | believed no | **[unknown]**; E31 checks that a BMC reboot leaves device and pending image alone |
| P10 | **Emulated power cycle / front-panel / host power event** at the bench (a bench control that restarts the device with `activate_pending=True`) | operator / facility | **to be added as a bench control in task 4**; the emulator has no such control today | no | would, as in P4 | the emulated control is testable; **what a real board does is [unknown, needs hardware]** |
| P11 | **In-band update path** from the host or another MCTP endpoint (PCIe VDM, host driver, vendor tool) | host-side software | not modelled | no | on a real device, possibly | **[unknown, needs hardware]**; the host is also an actor in the threat model |
| P12 | Out-of-band programmer, vendor tool, physical access | someone with physical access | not modelled | no | n/a | needs hardware; accepted-risk text required |

## A2. Results in the emulator (P07a task 4; details in VERIFY.md; every claim is "demonstrated in the emulator")
| Path | Result |
|---|---|
| P1 / P1b one-step update, apply-time label | the gate asks the right question (task 3) and the device also needs a permit; the label alone no longer decides |
| P2 / P3 permitted activation and rollback | work: the gate and the reset script obtain and send the permit (E20, E20b, E22c regressions pass) |
| P4 forced reset line | demonstrated: restart, no switch (E31a) |
| P5 other BMC process running a session | device-level only (unit tests); not exercised end to end |
| P6 damaged running bank next to an unstarted image | demonstrated: recovery mode, image untouched (E31d); self-repair to a confirmed older image still works (E22c) |
| P8 power cut during a transfer | unchanged, unit-tested |
| P9 BMC reboot | demonstrated: device and stored image untouched (E31c); separate finding F4 about the waiter that checks a later activation |
| P10 power cycle from outside the BMC (bench control) | demonstrated (E31b) |
| P11 host/in-band, P12 physical | not modelled: need hardware |

## B. Weaknesses that are not restarts but change what a restart does
- **F1 (P1b)**: the caller chooses which question the gate asks (apply time). Fix proposal: the gate asks `firmware.activate` whenever the package could activate immediately (decided in task 3 from the package header or by a device property), and `firmware.stage` only for a package the device will hold until reset.
- **F2 (P6)**: the self-heal can switch banks on its own. Fix proposal: when the active bank is damaged and the other bank holds an image that was never confirmed or never approved, the device starts in recovery mode instead of switching; only a token-authorised reset may switch.
- **F3**: a forced update (the force flag skips the device's version check, fd.py:79) is also what the rollback uses; downgrade protection lives in the release list (minimum version, signed rollback entries), not in the device.

## C. What exit criterion 2 asks for, per path
Each path must end up (a) only controllable by the BMC and gated, or (b) refused by the device unless a valid permit naming that image is presented, or (c) explicitly accepted by the owner in writing. Proposal (design demo in P07a):
- P1, P1b, P2, P3: the Coordinator issues an **activation permit** after the right decision (stage → none; activate → permit; rollback → rollback permit), bound to the exact component image the signed release list names for the package (ADR 0035, v2); the device switches only with a valid permit for the image it holds, checked again when the permit is used, and a failed or cancelled transfer discards it. A package that would activate on its own without a permit is held pending.
- P4, P5, P6, P9, P10: a start-up **without** a valid permit boots the old bank and leaves the image pending; the P6 self-heal enters recovery mode rather than switching to an unconfirmed bank.
- P8: already safe except through P6.
- P11, P12: cannot be closed in an emulator. "Needs hardware"; the real device must enforce an equivalent policy; the board design must decide who owns the reset wiring.

## D. Honest limits
- The permit policy is a **design demo** inside our own pretend device. A real vendor device may or may not offer such a feature.
- **The permit signing key is a file on the BMC that root can read, so root can obtain permits.** The permit stops an *accidental or unauthorised* restart from activating an image and makes every authorised activation visible; it does **not** stop root. Stopping root needs the key held outside the BMC's reach (hardware).
- Root can still hold the reset line low, kill the Coordinator or send raw MCTP (denial of service).
- Token, manifest and approval expiry depend on the BMC clock; clock manipulation is a threat (threat-model T8).
- The list is only as complete as our reading plus the reviewer's. Task 3 adds the list of update-start paths inside pldmd and the direct-session paths (`docs/security/update-paths.md`); E31 adds a test per row that the emulator can model (P1–P10); P11 and P12 stay documented as hardware.
