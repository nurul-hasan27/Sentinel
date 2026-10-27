# ADR 0043 · Surge capping policy and the power model
Date: 2026-10-27 · Phase: P08 · Status: accepted (prototype)

## Context
A rack that draws more than its power budget must be pulled back (F6). There is no real power hardware here.

## Decision
- A model of ours (`emulators/power`): a workload that wants watts (ramps), a budget (1000 W), a cap that pulls the draw down at 500 W/s, an energy integral, Redfish Power shape. Labelled "model" everywhere. `cap_fail` makes the limiter accept and ignore a cap.
- The Coordinator polls the model every second. Over budget: facility report kind `power`, critical, asserted. Rule `power-over-budget` runs step `set_power_cap` (cap = 95 % of the budget, then read back; the step is ok only if the read-back shows the limit). When the demand that wants to run (not the capped draw) stays below 85 % of the budget for 20 s: report deasserted; rule `power-normal` removes the cap, again with read-back.
- No safety hold: a cap is reversible and lifts itself. A failed step is recorded and escalated like a failed valve.
- A model that cannot be read is recorded once and retried every 5 s.

## Not done (and why)
No ramp-rate limit and no per-phase budget: the plan wanted both thresholds in rules.json; the budget comes from the model's own allocation and the shares from `facility.json` (cap 95 %, release 85 % for 20 s). No power-sim service on the BMC and no D-Bus power sensors: the Coordinator reads the model like it reads the cooling unit (DEVIATIONS).

## Evidence and links
Story E26; `emulators/power/tests`; C++ tests `Power.*` and `FacFixture.*Cap*`.
