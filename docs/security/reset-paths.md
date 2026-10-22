# Reset and activation paths of the emulated accelerator (P07a task 1)

Plain English: a staged firmware only runs after the device restarts. This page lists **every way the device can restart that exists in our emulator**, who can trigger it, and whether the Safety Coordinator is asked first. It is the checklist for exit criterion 2 and the base for story E31. It is written from reading our own code at commit af640fa; nothing here has been run yet, so every "gated" claim below is **[reading]** until E31 tests it. Emulated, not real hardware.

Why it matters: in the emulator, any restart that is allowed to activate a pending image switches the bank (`banks.boot(activate_pending=True)`, emulators/accelerator/banks.py:109-116). So a restart that the gate never sees is also an update that the gate never saw.

| # | Path | Who can trigger | Code | Asks the Coordinator? | Switches to the pending image? | Status |
|---|---|---|---|---|---|---|
| P1 | Staged flow, second pass: the update agent sends ActivateFirmware (self-contained) | the BMC update agent (pldmd), normally started by the gate path | emulators/accelerator/device.py:214-215 (`_fw_activate`), fd.py:106-115 | yes, if the update started through the PreUpdateTarget unit (gate); whether every pldmd route does is checked in task 3 | yes | [reading]; E31 |
| P2 | BMC reset line (GPIO V7) pulsed by `sentinel-device-reset` | the gate script, after an `allow` | meta-sentinel/.../sentinel-device-reset:9-14; bench.py:322-346 | yes (`firmware.activate`) | yes | [reading]; E20 shows it |
| P3 | BMC reset line pulsed by `sentinel-update-window` (rollback and recovery) | the health-window program | .../sentinel-update-window:50 | rollback uses its own single-use announcement (P07), not a fresh decision | yes (that is the point of a rollback) | [reading] |
| P4 | **Reset line driven directly by anything with root on the BMC** (`gpioset` on the same line) | any root process; no gate in the way | bench.py:322-346 watches the pin and calls `acc.reboot(...)` | **no** | **yes** | **gap [reading]**; E31 to prove |
| P5 | **A PLDM ActivateFirmware (or any PLDM request) sent over the lane by something other than the update agent** | anything on the BMC that can send on MCTP (root, other daemons) | device accepts PLDM requests from the lane; no sender check (device.py lane handlers) | **no** | yes if a pending image exists | **gap [reading]**; E31 |
| P6 | Fault injection: power cut mid-transfer | the bench (`fault/corrupt-image` block), test only | device.py:198-212, `activate_pending=False` | no | **no** (pending is discarded, old bank stays) | by design |
| P7 | Firmware that hangs after start: device stays silent until the next reset | the new firmware itself | device.py:238; banks.py:121 (heals from the other bank) | no | no (a recovery reset goes to the other bank) | [reading] |
| P8 | BMC restart or reboot (does it also reset the device?) | BMC | not modelled as a device reset | no | no, believed | **[unknown]**; E31 checks that a BMC reboot leaves the device and pending image alone |
| P9 | Host/server power cycle, tray AC power cycle, front-panel or BMC-independent reset button | operator / facility | **not modelled** in the emulator | no | would on real hardware if the device boots pending images | **[unknown, needs hardware]** |
| P10 | Out-of-band programmer or vendor tool | someone with physical access | not modelled | no | n/a | needs hardware; accepted-risk text required |

## What the exit criterion asks for, per path (criterion 2)
Each path must end up (a) only controllable by the BMC and gated, or (b) refused by the device unless a valid token for that image is presented, or (c) explicitly accepted by the owner in writing. Proposal in P07a (design demo):
- P1, P2, P3: the Coordinator issues an **activation token** after `allow` (or for the single-use rollback); the device switches only with a valid token.
- P4, P5, P7, P8, P9: restart **without** a token boots the old bank and leaves the image pending (the image is not lost, it just does not run).
- P6: already safe by design.
- P9, P10: cannot be closed in an emulator. Listed as "needs hardware"; the real device must enforce an equivalent policy, and the board design must decide who owns the reset wiring.

## Honest limits
- The token policy is a **design demo** built into our own pretend device. A real vendor device may or may not offer such a feature; this proves the orchestration and the refusal behaviour, not that real silicon can do it.
- Root on the BMC can still hold the reset line low, kill the Coordinator or send raw MCTP. The token stops a restart from *activating* an unauthorised image; it does not stop a denial-of-service reset.
- The list is only as complete as our reading. Task 3 adds the list of update-start paths inside pldmd (`docs/security/update-paths.md`); E31 adds a test per row.
