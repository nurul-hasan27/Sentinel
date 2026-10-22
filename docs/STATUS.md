# Status (keep under 40 lines — loaded every session)

- Current phase: P07 · Lifecycle - PROTOTYPE, built and verified in the emulator; exit criteria for production in docs/phases/P07-lifecycle/EXIT-CRITERIA.md; deviations await Nurul's per-item sign-off (open items: I²C failover flakiness -> P08; update-manager abort private)
- Approved phases: P00, P01, P02, P03, P04, P05, P06, P07
- Last closed phase: P06 (2026-10-22)
- Milestones: M1 (after P03) · M2 pitch cut (after P05) · M3 complete (after P09)
- Open decisions: see the latest PLAN.md "Questions for Nurul"
- Blockers: none
- Proposed (awaiting Nurul): P07a plan and P07h plan drafted 2026-10-22 (docs/phases/P07a-closure-and-bmc-update/PLAN.md, docs/phases/P07h-hitless-research/PLAN.md); owner accepted the decision list in chat 2026-10-22 (recommended answers, P07 deviation register signed off except item f); plan approvals themselves still need Nurul's own commands.
- Next action: Nurul reads docs/phases/P07-lifecycle/REPORT.md and accepts P07. After the project is complete: show it to the manager, then (D-014) ask the OpenBMC security list; test results of the carried staged-update patch and the private pldm notes wait for that. GATE: repo stays private.
- Cloud host: sentinel-vm DEALLOCATED. Spend ~$1.9 (P00) + ~$0.01 (P01) + ~$0.15 (P02) + ~$0.30 (P03) + ~$0.32 (P04) + ~$0.31 (P05) + ~$0.48 (P06) + ~$0.17 (P07).
