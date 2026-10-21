# Block · facility/cdu
Status: prototype (SIMULATOR) · Features: F3 · Since: P05

## In plain words
Starts a pretend water-cooling cabinet (a CDU) next to the emulated BMC: two pumps, one valve, two leak sensors. It is a simulator, not real hardware, and every answer it gives says so. Think of a training dummy beside the fire alarm.

## What happens inside (step by step)
1. operator → cdu-sim: start `emulators/cdu` on this computer (port 8070).
2. cdu-sim → operator: the block reads its Redfish pages back to prove it is up and healthy, valve open.
3. Later, the BMC's Safety Coordinator reaches it at `10.0.2.2:8070` (the emulator's name for this computer).
```mermaid
sequenceDiagram
  participant O as Operator
  participant C as CDU simulator (host)
  participant B as BMC Coordinator
  O->>C: start (port 8070)
  O->>C: GET CoolingUnit, valve (check)
  B->>C: poll pumps, PATCH valve (later steps)
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| pumps | integer | 2 | number of pumps |
| port | integer | 8070 | where it listens; the BMC image expects 8070 (`/etc/sentinel/facility.json`) |

## Requires / provides
Requires nothing. Provides `cdu.attached`.

## Engineering detail
`emulators/cdu/cdu.py`: a `Cdu` state machine (pumps OK/Critical, valve percent, leak states) behind a threaded HTTP server. The tree follows the DMTF `public-cooling-unit` mockup (CoolingUnit, Pumps, LeakDetection, LeakDetector, Sensor, Control); the mockup has no valve resource, so the valve is a `Control` (`Chassis/CDU/Controls/PrimaryValve`, ADR 0022). Changes inside the simulator are shown in the trace with probe `emulator`. Fault injection uses `POST /sim/...` (not Redfish).

## Reused vs new code
Shape reused from the DMTF mockup (BSD-3, shape only). Behaviour is new. No upstream valve/pump daemon exists yet (dbus-sensors 82574 is open and is watched, not carried).

## How it is verified
`emulators/cdu/tests` (11 tests), `blocks/facility/cdu/tests`, and stories E12, E12b, E13, E14.

## Known limits
Not a model of real CDU physics or timing. Plain HTTP, local bench only.

## History
See docs/phases/P05-facility/LOG.md.
