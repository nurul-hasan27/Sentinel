# Block · facility/thermal-plant
Status: prototype · Features: F2, A2 · Since: P07a (H1) · **A MODEL of ours, not real hardware**. Emulated, not real hardware.

## In plain words
A small model of a cooled rack and its host, so a test can show what would happen while the BMC is restarting and nobody is watching the fans. With the fans stopped the rack warms 0.5 degrees every second and reaches the 70-degree limit after a minute; with the fans at full duty it settles at 55 degrees. What real fans do while a real BMC resets is **not known** for the real board; the model has a setting for it. Like a flight simulator: it cannot tell you what the real aircraft does, only whether the checklist works.

## What happens inside
1. `start` runs `emulators/thermal` on this machine: the plant (temperature), the pretend host (a workload counter, a thermal trip at 70 C, and a watchdog that can be armed) and a small HTTP service the BMC reaches as `10.0.2.2:<port>`.
2. The host probes the BMC's web interface every half second to know whether the BMC answers; while it does not, the plant applies the board setting (`stop`: fans to 0, the worst case in public evidence; `hold`; `full`).
3. `read` reports temperature, highest temperature, effective fan duty, whether the host tripped, the work done and any alarms. `set-pumps` sets the fraction of pumps running.

## Parameters
`action`, `board_on_bmc_loss`, `port`, `pumps_ok`, `max_temp_below`, `work_still_running`.

## Requires / provides
Requires nothing; provides `thermal.model`.

## Engineering detail
`emulators/thermal/{plant,host,server}.py`; `LocalBench.start_thermal`. Fixed numbers: PLAN.md section 4 of P07a. Public evidence about real boards: docs/research/hitless/01a-source-log-bmc.md S31-S35. **Limits:** a model of ours; the host-BMC channel a real host-side agent needs is not modelled; the real fan behaviour during a real reset is unverified.

## Reused vs new code
New.

## How it is verified
Unit tests (`emulators/thermal/tests`), stories E37 and E38.
