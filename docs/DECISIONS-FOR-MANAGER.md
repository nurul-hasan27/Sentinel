# Decisions log (plain language, newest at the bottom)

Purpose: one place to explain *what we chose, why, what else we considered, what it cost*.
Format per entry: date · decision · why · alternatives · cost/impact · evidence/ADR.

## 2026-10-19 · D-001 · Where work runs
- **Decision:** Claude Code, editing, docs, git, Python and web-console work run on Nurul's Mac. Only heavy jobs (OpenBMC build, QEMU bench, SPDM/PLDM tests, long soaks) run on an Azure Linux VM that is switched on only while needed.
- **Why:** The Mac (M1, ~40 GB free) cannot run Yocto builds; the Azure credit ($100) is finite, so the VM must not idle.
- **Alternatives:** Claude Code inside the VM over SSH (simpler, but the VM bills while we merely think).
- **Cost:** Saves most compute hours. See COST-LEDGER.

## 2026-10-19 · D-002 · Cloud offer
- **Decision:** Azure for Students ($100, no card, hard spending cap).
- **Why:** Free credit already available; hard cap means no surprise bill.
- **Risk:** Student subscriptions limit regions and vCPU quota; the VM size is chosen only after checking quota with `az vm list-usage` (no spend before that).

## 2026-10-19 · D-003 · Repository
- **Decision:** Private GitHub repo now, public later.
- **Why:** The clean-room check (nothing from the internship/employer) is still open; going public before it is reviewed is the riskier order.

## 2026-10-19 · D-004 · Starter kit adopted with one fix
- **Decision:** Unpacked the Sentinel Claude kit (rules, phase gate, agents, templates). Replaced GNU-only `sha256sum` with `shasum -a 256` in the phase-approval script so approvals work on macOS. Kept the original README intro and moved the kit README to `docs/KIT-README.md`.
- **Why:** The kit assumed a Linux host; approvals happen on the Mac.
