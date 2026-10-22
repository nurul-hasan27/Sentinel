# ADR 0033 · P07 is split: P07a (build) and P07h (hitless research)
Date: 2026-10-22 · Phase: P07 · Status: **accepted in principle by Nurul (2026-10-22); docs/PHASES.md updated**

## Context
"Rebootless" means three things: H1 the BMC updates itself while the server keeps running; H2 a managed device takes new firmware without rebooting the host; H3 the component never goes dark, with instant undo. P07 as approved and built is a prototype of H2 in the emulator (stories E20-E23c, see EXIT-CRITERIA.md). The owner also asked to fix the five security/safety gaps found in review before the next phase, and to run an honest research track on H3.

## Decision
1. The existing P07 (docs/phases/P07-lifecycle, plan approved, built) stays as the **prototype baseline for H2**. Its plan, evidence and report are not edited.
2. **P07a** (new; needs its own PLAN.md and approval): (S) closure of the five gaps in the emulator as far as an emulator can, with an explicit "needs hardware" remainder; (H1) BMC self-update with the blind window handled by the Safety Coordinator; (H2) the H2 stories re-run on the closed design, including the hardened image.
3. **P07h** (new; needs its own PLAN.md and approval): the H3 research track, stages R0-R4, each ending with a stop and the owner's approval; output under docs/research/hitless/. Stage approvals are recorded in the decision log (see the tooling note).
4. Order: P07a-S first, then P07a-H1; P07h R0-R2 are reading and need no cloud time, so they can overlap P07a; R3 follows P07a-S. P08 starts after P07a is accepted; P07h may continue alongside.

## Tooling check (read, not run)
The approval script finds `docs/phases/PNN-*/PLAN.md`. For P07, P07a and P07h the patterns `P07-*`, `P07a-*`, `P07h-*` each match only their own folder (checked with a scratch directory), so the new phase names work as they are. The guard hook blocks any file named exactly APPROVED and any shell command that mentions the approval script, so Claude cannot create approvals.
Gap found: P07h has stage gates after its plan is approved, and nothing recorded them. **Done (2026-10-22)**, with tests in orchestrator/tests/test_gate_tools.py (they run in scratch repositories, never here): the guard also protects names starting with `APPROVED-`; the approval script accepts a stage (`P07h R1` writes `APPROVED-R1`; the plan must be approved first and each stage needs the one before). Until Nurul has used it once himself, each stage approval is also copied with its time into 05-decision-log.md.

## Further instructions from the owner (2026-10-22)
Execute P07a-S first, then P07a-H1; P07h R0-R2 may overlap; R3 waits for the P07a-S review; P08 waits for P07a acceptance. H1 BMC image-upload tests stay blocked until D-014 is resolved. Gerrit 95704 is investigated before anything is proposed and is not applied. The five-gap scope stays, hardware limits are documented, and no hitless claim is made without evidence.

## docs/PHASES.md diff (proposed)
```diff
--- a/docs/PHASES.md
+++ b/docs/PHASES.md
@@ ## P07 · Lifecycle (L1–L7)
-- Two-bank firmware device in the emulator; staged two-pass update (with the
-  proposal's authors); safety gate on Pre/PostUpdateTarget; health window and
-  rollback; post-update attestation; BMC self-healing; hitless experiments (research).
-- Blocks: `lifecycle/stage-update`, `lifecycle/activate`, `fault/corrupt-image`,
-  `lifecycle/rollback-check`, `lifecycle/heal-check`.
-Verify: E20–E23c (E19 is the P06 CVE watch); dark-time baseline vs staged recorded.
+- **P07 (done, prototype baseline for H2):** two-bank firmware device in the emulator;
+  staged two-pass update; safety gate on Pre/PostUpdateTarget; health window and
+  rollback; post-update attestation; BMC self-healing; dark-time baseline vs staged.
+  Stories E20–E23c (E19 is the P06 CVE watch). Classified PROTOTYPE; production exit
+  criteria in docs/phases/P07-lifecycle/EXIT-CRITERIA.md.
+
+## P07a · Lifecycle closure and BMC self-update (H1 + H2 hardened)
+- S: signed release list checked before the first byte (gate and update agent);
+  reset-path audit and prevention design; authenticated, independently approved hold
+  release; off-box ledger checkpoints and key stand-in; BMC firmware recovery
+  procedure (emulator part, hardware remainder listed); lifecycle stories on the
+  hardened image.
+- H1: BMC image update with the blind window handled (safe fixed fan/pump state,
+  host-side watchdog, resume and catch-up of missed events); peer-BMC cover (A2) as a
+  simulated option.
+- Blocks: `lifecycle/bmc-self-update`, plus changes to `lifecycle/stage-update`,
+  `lifecycle/activate`, `fault/corrupt-image` and the new `observe/dark-time`.
+Verify: stories numbered in the P07a plan (E24–E26 stay with P08).
+
+## P07h · Hitless research track (H3)
+- Stages R0 frame, R1 read, R2 choose, R3 experiment, R4 conclude; each ends with a
+  stop. Output docs/research/hitless/ (00–09) and docs/devlog. Experiments are stories
+  plus blocks (`lifecycle/handover` candidate, `observe/dark-time`), measured the same
+  way for classic, staged and each candidate. Verdict scale: works in the emulator /
+  works with conditions / partly / not feasible (with evidence) / needs real hardware.
+Verify: the "dark time compare" story draws one timeline per approach from the real trace.
```

## Consequences
Two new approvals are needed (the P07a and P07h plans) before any building or research starts. Existing P07 evidence stays valid for what it proved.
