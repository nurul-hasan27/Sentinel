---
name: phase-plan
description: Research and write the plan for one project phase, then stop for approval. Use when starting any phase PNN.
argument-hint: "[PNN]"
disable-model-invocation: true
---
Plan phase $ARGUMENTS. Do not write implementation code in this workflow.

1. Read `docs/STATUS.md`, `docs/PROJECT_BRIEF.md`, `docs/DEMO_SYSTEM.md`, and the
   $ARGUMENTS section of `docs/PHASES.md`. Read the previous phase's REPORT.md.
2. Delegate research to the `upstream-scout` subagent: for every capability in
   scope, find what already exists (merged code, open Gerrit changes, mailing-list
   threads, DMTF tools, kernel/QEMU support, other open projects). Ask it for file
   paths, commits, links and dates.
3. Re-verify any fact from PROJECT_BRIEF that this phase depends on. If a fact
   changed, update the brief and say so.
4. Create `docs/phases/$ARGUMENTS-<short-name>/PLAN.md` from
   `docs/templates/PLAN.md`. Fill every section. Acceptance criteria must be
   measurable and map to stories or commands. List the blocks this phase adds.
5. Add new reuse decisions to `docs/reuse-register.md` (decision column may say
   "proposed").
6. Update `docs/STATUS.md`: phase planned, waiting for approval.
7. Present to Nurul: the plain-words summary, the blocks, the acceptance table,
   risks, cost estimate, and the questions. Then STOP.
   Tell him: approve with `scripts/approve.sh $ARGUMENTS`, or ask for changes.
