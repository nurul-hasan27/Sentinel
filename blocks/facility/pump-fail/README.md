# Block · facility/pump-fail
Status: prototype (SIMULATOR) · Features: F3 · Since: P05

## In plain words
Makes one pump of the pretend cooling unit stop working, or run again. The BMC finds out by asking the unit, not because we tell it.

## What happens inside (step by step)
1. operator → cdu-sim: pump 2 becomes "Critical" (failed); flow drops by half.
2. The BMC's Coordinator polls the unit's pumps every few seconds, sees the change and reports `Environmental.1.1.PumpFailed` on the live event stream.
3. The Coordinator applies rule `pump-failed`: recommendation `reduce-load`, hold `cooling-degraded`.
4. On restore, rule `pump-restored` closes that hold by itself (named `rule:pump-restored` in the ledger).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| pump | string | "2" | which pump |
| mode | fail, restore | fail | break or repair |

## Requires / provides
Requires `cdu.attached`. Provides `pump.failed`.

## Engineering detail
Calls `Cdu.fail_pump / restore_pump` in the simulator. Detection is a poll on the BMC (`readPumps` in `daemons/sentinel-coordinator/src/actuators.cpp`, 3 s period, 30 s back-off while the unit is unreachable). Poll latency is part of the story's timing, not a hardware figure.

## Reused vs new code
Event id from the DMTF Environmental registry (already in bmcweb). Poller and rules are new.

## How it is verified
`blocks/facility/pump-fail/tests`, Coordinator tests (`facility_test.cpp`), story E13.

## Known limits
Emulated, not real hardware. Simulator only. A real unit would push its own events; this poll is our simplification (ADR 0022).

## History
LOG.md.
