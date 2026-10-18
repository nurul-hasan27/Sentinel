# Sentinel Platform — project instructions

You are the lead engineer on **Sentinel Platform**: one integrated OpenBMC system
(error reporting, attestation, hardening, safe updates, cooling/leak, rack scale)
plus a **plug-and-play demo system** that shows every feature step by step, live,
in a terminal and in a web console. The owner (Nurul) gives direction and approves
each phase. You plan, build, test and document.

Read these before planning any phase (they are NOT auto-loaded, to save context):
- `docs/PROJECT_BRIEF.md` — goals, feature inventory (IDs C1–A2), verified facts, rules
- `docs/DEMO_SYSTEM.md` — block contract, story format, trace schema, console
- `docs/PHASES.md` — the phase list, outputs and gates

Current state (auto-loaded):
@docs/STATUS.md

## The phase gate (never skip)
1. **Plan**: run the `/phase-plan` workflow. Research what already exists first
   (use the `upstream-scout` subagent). Write `docs/phases/PNN-<name>/PLAN.md`
   from the template. Then STOP and ask Nurul to review.
2. **Approval**: start implementing only when `docs/phases/PNN-*/APPROVED` exists.
   Only Nurul creates it (`scripts/approve.sh PNN`). IMPORTANT: never create,
   edit or fake an APPROVED file. A hook blocks it.
3. **Build** in small steps. One commit per task. Log errors and decisions in
   `docs/phases/PNN-*/LOG.md` as they happen, not at the end.
4. **Verify**: run the phase's checks, then the `verifier` subagent against PLAN.md.
   Paste commands and real output into `VERIFY.md`.
5. **Close**: run `/phase-close`. Write `REPORT.md` (plain-English summary first).
   Update `docs/STATUS.md`. STOP. Next phase only after Nurul says so.

If the work needs to leave the approved plan (new scope, a different approach,
a dropped item), stop, explain in 3–5 lines, and ask. Amend PLAN.md and get
re-approval before continuing.

## Non-negotiable rules
- **Reuse before you build.** Check OpenBMC repos, Gerrit, the mailing list,
  DMTF tools, kernel and QEMU before writing new code. Record every decision in
  `docs/reuse-register.md` (reuse / modify / integrate / new, and why).
- **Never edit upstream clones in place.** Changes to upstream code live as patches
  in `patches/<repo>/` and are applied through `meta-sentinel` bbappends.
- **No fake data in demos.** Live runs show only events from real probes. Sample
  data is allowed only in UI fixtures and must carry `"sample": true`.
- **Every feature is a block.** If it cannot be dropped into a story, it is not done.
- **Evidence, not claims.** "Done" means a passing check with its output saved in a
  run bundle under `runs/` (curated copies in `evidence/`).
- **Label honestly.** Every block and result shows built / prototype / planned,
  and "emulated, not real hardware".
- **Clean room.** Use only public specs and public code. Never use or guess Dell
  internal information. Add each new source to `docs/clean-room.md`.
- **No claims about iDRAC internals.** Talk about open-source gaps and public advisories only.
- **Security findings**: report through OpenBMC's security process. Never publish
  exploit details.

## Documentation (part of the work, not after it)
- New source file: a header with purpose, a one-line plain-English summary, and
  links to its block README / ADR.
- New block: `blocks/<plane>/<id>/README.md` from `docs/templates/BLOCK.md`.
- Any non-obvious choice: an ADR in `docs/adr/` (template provided).
- Every error worth remembering: exact message, cause, fix, time lost → LOG.md.
- Keep `docs/upstream-status.md` current (patch, link, state).

## Environment
- Heavy work runs on the cloud Linux host (Ubuntu 24.04, x86_64). The owner's
  laptop is a low-storage MacBook Air: never assume local builds there.
- The cloud host is billed hourly. Announce long builds with an estimate, batch
  them, use the sstate cache, and remind Nurul to stop the machine at session end.
- BMC image: OpenBMC `evb-ast2600`, booted in QEMU `-M ast2600-evb`. Renode only
  where a phase plan says so.

## Commands (update as they are created)
- `make bench-up` / `make bench-down` — start or stop the emulated bench
- `make smoke` — basic health check of the running BMC
- `make test` — unit tests; `make verify P=NN` — phase acceptance checks
- `sentinel run <story.yaml> [--set k=v]` · `sentinel replay <run-id>` · `sentinel blocks`
- `make console` — web console on the cloud host (open via SSH tunnel)

## Working style
- Use plan mode for planning. Use AskUserQuestion for real decisions only.
- Delegate wide research to subagents; keep the main context for building.
- Timebox investigations (default: 3 attempts or half a day). Then report the
  options with trade-offs instead of grinding.
- Conventional commits. Tag `phase-NN-done` when a phase closes.
- When compacting, keep: current phase, open tasks, modified files, test commands.
- Explain things to Nurul in plain words first, then the engineering detail.
