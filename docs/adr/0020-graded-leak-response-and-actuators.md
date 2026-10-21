# ADR 0020 · The Coordinator answers a leak in grades and runs real steps through actuators
Date: 2026-10-21 · Phase: P05 · Status: accepted

## Context
P03 gave the Coordinator advice only (holds, recommendations). A leak needs actions that happen, in order, with proof, and a failed action must never be silent.
## Options considered
1. Handler units act on their own (close valve, power off) and tell the Coordinator afterwards. Simple, but the policy lives in shell units and the order and evidence are lost.
2. The handler only reports; the Coordinator decides by JSON rules (kind `facility`) and runs each step through an actuator, one ledger entry per step. (chosen)
## Decision
Grades: 0 dry/normal, 1 warning, 2 critical. A rule lists ordered `steps` (`close_valve`, `hold`, `request_power_off`). Critical leak: close the valve (PATCH, then read the valve back; ok only if the read-back says closed), set hold `leak-critical`, request chassis power-off from the real state manager. A failed step is a ledger entry plus an `escalation` entry; later steps still run (power-off is not skipped because the valve was unreachable). Holds are released by a named person; the pump hold `cooling-degraded` is released by its own rule (`rule:pump-restored`) because the risk is lower. The hold blocks `firmware.activate` and `host.power_cycle`; it never blocks the power-off request itself (the veto only covers power cycle).
## Consequences
Policy is reviewable JSON. The power-off is a request: on the emulated evb board there is no host, so we claim only that the state manager accepted it. New ledger entry types: `facility_received`, `actuation`, `escalation`, `cdu_unreachable`, `cdu_reachable`, `facility_rejected`. A silent CDU poll cannot report a pump as working (unreadable = no report).
## Evidence and links
daemons/sentinel-coordinator/test/facility_test.cpp; stories E12, E12b, E13, E14.
