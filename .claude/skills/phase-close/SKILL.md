---
name: phase-close
description: Verify, document and close the current phase, then stop. Use when all tasks in an approved phase are done.
argument-hint: "[PNN]"
disable-model-invocation: true
---
Close phase $ARGUMENTS.

1. Confirm `docs/phases/$ARGUMENTS-*/APPROVED` exists. If not, stop and say so.
2. Run every check in PLAN.md §7 for real (`make verify P=<NN>` plus stories).
   Save run bundles; copy the curated ones to `evidence/$ARGUMENTS/`.
3. Fill VERIFY.md with commands and real output. No check passes without output.
4. Run the `verifier` subagent: compare the diff and evidence against PLAN.md.
   Fix real gaps. Record accepted limitations.
5. Run the `explainer` subagent to review the new block READMEs and write the
   REPORT.md "For a manager" section in plain words.
6. Write REPORT.md from the template. Pull "What it took" from LOG.md.
7. Update `docs/STATUS.md`, `docs/upstream-status.md`, `docs/reuse-register.md`,
   `docs/PHASES.md` (if refined), and today's devlog.
8. Commit, tag `phase-<NN>-done`. Present the report summary to Nurul and STOP.
