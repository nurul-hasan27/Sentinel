# Sentinel Platform — Claude Code starter kit

This folder sets up Claude Code so it plans, builds, tests and documents the
project phase by phase, with you approving each phase.

## What's inside
| File | What it does |
|---|---|
| `KICKOFF.md` | The first prompt to paste, plus short prompts for every later step |
| `CLAUDE.md` | Rules Claude Code reads every session (kept short on purpose) |
| `docs/PROJECT_BRIEF.md` | Goals, the 42-item feature inventory, verified facts with links |
| `docs/DEMO_SYSTEM.md` | The plug-and-play design: blocks, stories, trace format, probes, console |
| `docs/PHASES.md` | Phases P00–P09: outputs, checks, demo for each |
| `docs/STATUS.md` | Where the project is right now (loaded every session) |
| `docs/templates/` | PLAN, LOG, VERIFY, REPORT, ADR and BLOCK templates |
| `.claude/skills/` | `/phase-plan`, `/phase-close`, `/new-block`, `/log` |
| `.claude/agents/` | `upstream-scout` (finds existing code), `verifier` (independent check), `explainer` (plain-English text) |
| `.claude/hooks/guard.sh` + `.claude/settings.json` | Blocks Claude from approving its own phases or editing upstream clones |
| `scripts/approve.sh` | You run this to approve a phase plan |

## How to start
1. On the cloud Linux host: create an empty git repo, copy this kit's contents into
   it, and commit. Install `jq` (the hook needs it).
2. Run `claude --permission-mode plan` in the repo root.
3. Paste the prompt from `KICKOFF.md`.
4. Answer its questions. Review the P00 plan. Approve in your own terminal with
   `scripts/approve.sh P00`.

## The loop for every phase
`/phase-plan PNN` → read PLAN.md → `scripts/approve.sh PNN` → "PNN is approved, build it"
→ `/phase-close PNN` → read REPORT.md → next phase.
