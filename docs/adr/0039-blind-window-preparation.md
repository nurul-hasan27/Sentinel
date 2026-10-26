# ADR 0039 · Before the BMC restarts, the Coordinator prepares the rack; afterwards it reads what it missed
Date: 2026-10-23 · Phase: P07a (H1) · Status: demonstrated in the emulator (E37, E38 x3, E39 x3, 2026-10-25); accepted only when Nurul accepts the evidence

## Context
A BMC that updates itself must restart, and public sources show nothing that keeps fans, pumps and leak sensors under watch meanwhile (docs/research/hitless/). Whether the board keeps fans spinning during a real SoC reset is unknown and board-specific. We cannot test that here; we can test how the Coordinator prepares for and recovers from the gap against a model.

## Options considered
1. Do nothing special (the classic restart). Measured as the contrast run (E37).
2. A cooperating peer BMC covers the window. Stretch in the plan; not built.
3. **Prepare, watch from outside, catch up afterwards.** Chosen: small, built from parts we already have (rules, ledger, cooling-unit simulator).

## Decision
- A Coordinator method `PrepareBlindWindow(reason)` first asks its own rules about the action `bmc.restart` (rule `leak-blocks-bmc-restart`: an open critical-leak hold defers it). Only on "allow" does it (a) read the cooling unit's event log position and store it in a file under /var/lib/sentinel, (b) tell the thermal service to hold a safe fan duty and arm a host-side watchdog (30 s). The order is cursor first, so nothing after arming can fall before it. Everything, including a rack that did not confirm, is written to the ledger (`blind_window_prepared`).
- After start-up the Coordinator reads a stored cursor, fetches the log since then (`/sim/events?since=N`), hands each leak or pump change to the normal facility rules (so the answer is the same as if it had been live), tells the watchdog to stand down, and writes `blind_window_caught_up`. If the unit cannot be read the cursor is kept and the attempt repeated every 10 s (30 times).
- The answer is not delayed: valve and hold are done first. The chassis state manager is often not on the bus yet right after a restart, so a failed power-off request is repeated every 10 s (at most 12 times) and every attempt is a ledger entry (`retry_of`). In E38 the first request failed in 3 of 3 runs and the retry delivered it.
- The cooling unit's log has sequence numbers; the cursor is a sequence number, not a time, so a clock change cannot lose events.

## Consequences
- Only events kept in a persistent source can be caught up (the cooling unit's log). A leak line that is only a momentary signal on the BMC's own GPIO is re-read by its own unit and is not part of the catch-up.
- The safe state is a model; nothing here shows real fans keep spinning. The watchdog needs a host-BMC channel that is not modelled.
- The restart in the bench is a guest reboot of the same image (DEVIATIONS 13).
- Root on the BMC can skip the preparation; this is an orchestration aid, not an enforcement.

## Evidence and links
Unit tests `blindwindow_test.cpp` (11), `emulators/cdu` and `emulators/thermal` tests, block tests; stories E37, E38, E39 (evidence/P07a/final, numbers in VERIFY.md). Block README: blocks/lifecycle/bmc-self-update/README.md.
