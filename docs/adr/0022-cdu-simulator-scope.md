# ADR 0022 · The cooling unit (CDU) is a host-side simulator shaped like the DMTF mockup
Date: 2026-10-21 · Phase: P05 · Status: accepted

## Context
Leak response needs something to close and something to fail: a valve and pumps. There is no real CDU, and the open dbus-sensors valve monitor (82574) is hardware-GPIO oriented and unmerged.
## Options considered
1. A GPIO-driven valve on the emulated BMC (needs 82574 and more QEMU wiring; shows only a line level).
2. A host-side Python simulator that speaks the Redfish liquid-cooling model, with state and behaviour; the Coordinator's actuator drives it over HTTP at 10.0.2.2.
## Decision
Option 2 (`emulators/cdu/`). Resource names and fields follow the DMTF `public-cooling-unit` mockup (CoolingUnit, Pump, LeakDetection, LeakDetector, Sensor, Control). The mockup has no valve resource, so the valve is a `Control` (`Chassis/CDU/Controls/PrimaryValve`, percent open, 0 = closed): our choice, labelled as such. Pump failure and leak states are injected by `POST /sim/...` (simulator control, not Redfish). Every resource carries `Oem.Sentinel.simulator = true`.
## Consequences
Everything about the CDU is "simulator" in every label. Valve close can be confirmed by reading the state back. No claim about real CDU timing or behaviour. Plain HTTP on a local bench address only.
## Evidence and links
emulators/cdu/tests (11 tests), PLAN.md section 4, docs/reuse-register.md.
