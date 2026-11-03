# Can firmware be updated without stopping service? A short brief
Plain English, for a manager. Everything below was measured in an emulator (a software model of the BMC, the accelerator and the rack). It is **not real hardware**. Public sources only.

## The question
When we update firmware on an accelerator, or on the BMC that supervises it, how long is something out of service, and can that be made invisible?

## The answer in three lines
1. **Truly zero is not on offer** [reading: public specs and papers, docs/research/hitless/02-prior-art.md]: every system we studied pauses for a moment, but a declared and bounded one. So we say **bounded**, not "hitless".
2. **We can make the pause short, checked and safe.** Accelerator: silent 3.0 s, and the BMC now confirms it came back. BMC: the rack stays safe while it restarts (it stays dark about 2.6 to 3.4 minutes either way: web interface 155 to 191 s, shell 170 to 204 s). Two BMCs: the second takes over in 18 seconds and keeps the records.
3. **Our contribution is evidence, not a new invention:** an independent test of an open, unreviewed upstream OpenBMC change, a reproducible way to measure the pause, and two concrete review notes.

## Comparison (emulated; "dark" = not answering)
| Approach | What goes dark | For how long | What is protected | Verdict |
|---|---|---|---|---|
| Plain BMC restart (control, E37, 1 run) | everything the BMC watches | web interface 191 s, shell 204 s; model rack reached 135 °C, host lost its work | nothing | the problem |
| **Prepared BMC restart (E38, 3 runs)** | the BMC (web interface 155 to 175 s, shell 170 to 195 s) | same dark time, but model rack peaked 56-59 °C, host kept working, leak answered 3 s after the BMC came back, 0 events lost | the host and the rack | works with conditions |
| **Peer BMC takes over (E39b)** | no active BMC for ~18 s (budget 20 s) | 18.0-18.6 s | holds and records kept, 0 missing | works with conditions |
| Accelerator, staged update (control) | the device | 3.0 s | – | baseline |
| **Accelerator, self-contained activation + check** | the device | 3.0 s, confirmed back at ~6.3 s | failure is caught: a device silent 40 s is reported failed | works with conditions |
| Cable cut 8 s during activation | the update session | the device was seen again right after the cable returned (~8.7 s) | update still correct | partly |
| Kernel live patch, hot kernel swap | – | – | – | not possible on this BMC chip (32-bit ARM / dual core) |

## What is new, honestly
- **Not new:** the idea of bounded pauses, dual BMCs, or drain-before-update. All exist elsewhere.
- **New (our work):**
  1. A reproducible test of the open pldm change series 96364-96367 (self-contained activation) on a newer pldm, with numbers: the series makes the BMC confirm the device returned (5/5 vs 0/3 on the old code), and, with one small rule on our side, record a failure when it does not (3/3).
  2. Found that two open upstream changes (93800 staged state, 96366 self-contained activation) overlap in 9 places and need to be reconciled.
  3. A method that measures dark time from probes, the same way for the device runs (a control and a failure case for the pldm series; the BMC results use the earlier thermal-model and hold-watch probes).

## What we did not show
Real hardware (none was used). A hand-over inside the device (A2). A rollback after the failure case (the failure is recorded, the rollback was not exercised). Dark time on the control and monitoring planes with the same probes (only the device plane was measured with them). A third BMC. Hardened-image runs of the peer takeover. Anything about how long real devices stay silent.

## What we need next (suggestions)
1. Your OK to share the test results with the OpenBMC community (after the clean-room check).
2. Access to a real firmware device and a second BMC board for a short trial.

*Details: 06-results.md (numbers), 07-verdicts.md, 08-design.md, 04-hypotheses.md; evidence in evidence/P07h-A1, evidence/P07h-A12, evidence/P07a, evidence/P09.*
