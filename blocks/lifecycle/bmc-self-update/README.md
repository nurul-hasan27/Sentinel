# Block · lifecycle/bmc-self-update
Status: prototype · Features: L6, F2 · Since: P07a (H1) · **BENCH-EMULATED restart of the same image, MODEL rack: not a test of the real update manager, not hardware. Fan behaviour during a real BMC reset is unverified.**

## In plain words
When the BMC updates itself it has to restart, and for about two minutes nobody watches the fans, the pumps or the leak sensors. This block restarts the emulated BMC, either the plain way (`prepare: false`) or after the Coordinator has prepared (`prepare: true`), and measures that blind window: how hot the model rack gets, whether the host's watchdog notices the silence, and whether a leak that starts during the window is found and answered once the BMC is back.

## What happens inside
1. `prepare: true`: calls the Coordinator method `PrepareBlindWindow(reason)`. The Coordinator asks its own rules about `bmc.restart` (an open critical-leak hold defers it), then notes the cooling unit's event cursor in a file that survives the restart, then tells the thermal service to hold the safe fan duty and arm the host watchdog (30 s). Everything it did, and anything that did not work, is in the ledger entry `blind_window_prepared`.
2. The block runs `systemctl reboot` over SSH and polls Redfish and SSH every 0.5 s to measure the time each was unreachable.
3. `leak_at_s` seconds after the restart command a critical leak is injected into the cooling-unit simulator.
4. After the BMC is back the Coordinator reads the cooling unit's log from the stored cursor, answers each leak or pump change as if it were live, disarms the watchdog and writes `blind_window_caught_up`. The block waits for that, then reads the plant, the watchdog alarms and the ledger.

## Parameters
`prepare` (true), `reason` (bmc-update), `leak_at_s` (20; 0 = no leak), `timeout_s` (400), `settle_s` (60).

## Outputs
`redfish_dark_s`, `ssh_dark_s`, `max_temp_c`, `host_tripped`, `alarms`, `alarm_after_s`, `caught_up`, `leak_response_s` (ledger timestamps, whole seconds, from `daemon_started` to the leak hold), `persistent_events` (leak and pump changes the cooling unit logged after the restart began), `answered_events` (facility reports the Coordinator handled after it came back), `events_lost` (the difference). The BMC ledger and its public key are saved in the run bundle.

## Requires / provides
Requires `bmc.running`, `thermal.model` (and the cooling-unit simulator); provides `bmc.restarted`, `timing.measured`.

## Honest limits
- No image is replaced: the same image restarts (a bench QEMU restart would lose the BMC's writable state, which the catch-up needs). A real self-update also writes and verifies the new image; that path is not exercised (D-014).
- The rack, the pumps and the host are our model with fixed numbers (docs/phases/P07a-closure-and-bmc-update/PLAN.md section 4). Safe state proves the orchestration, not that real fans keep spinning.
- The watchdog watches the BMC's web interface from the bench; a real host-side agent needs a host-BMC channel that is not modelled.
- The leak is injected into the cooling-unit simulator's persistent log; leak lines wired to the BMC's own GPIO are re-read by their own units and are not part of the catch-up.
- Timings are emulated (TCG).

## Reused vs new code
New: Coordinator `blindwindow.cpp`, `emulators/thermal`, CDU `/sim/events`, this block. ADR 0039.

## How it is verified
Stories E37 (classic) and E38 (prepared); C++ unit tests `blindwindow_test.cpp`; block unit tests.
