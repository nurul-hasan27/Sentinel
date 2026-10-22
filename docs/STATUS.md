# Status (keep under 40 lines — loaded every session)

- Current phase: P07 · Lifecycle - PROTOTYPE, built and verified in the emulator; exit criteria for production in docs/phases/P07-lifecycle/EXIT-CRITERIA.md; deviations await Nurul's per-item sign-off (open items: I²C failover flakiness -> P08; update-manager abort private)
- Approved phases: P00, P01, P02, P03, P04, P05, P06, P07, P07a, P07h (stage R1)
- Last closed phase: P06 (2026-10-22)
- Milestones: M1 (after P03) · M2 pitch cut (after P05) · M3 complete (after P09)
- Open decisions: see the latest PLAN.md "Questions for Nurul"
- Blockers: none
- P07a (approved 2026-10-22, in progress): Part S tasks 1-10 built and demonstrated in the emulator (independent review done; its findings are being fixed) (signed release list, every update route, activation permit, two-person hold release, off-box ledger witness, bench-emulated BMC recovery, hardened-image lifecycle, one-step vs staged timing); evidence in evidence/P07a, running record in docs/phases/P07a-closure-and-bmc-update/VERIFY.md. Next: Part S review stop, then H1 (tasks 11-14: thermal plant, blind-window preparation, BMC self-update, E37-E39). Not met: TPM key, real hardware recovery (criteria 5 and 6), finding F4 (staged waiter lost on BMC reboot).
- P07h (approved 2026-10-22): R1 reading done (docs/research/hitless/); waiting for Nurul's own stage approval for R2.
- Next action: Nurul reads docs/phases/P07-lifecycle/REPORT.md and accepts P07. After the project is complete: show it to the manager, then (D-014) ask the OpenBMC security list; test results of the carried staged-update patch and the private pldm notes wait for that. GATE: repo stays private.
- Cloud host: sentinel-vm DEALLOCATED. Spend ~$1.9 (P00) + ~$0.01 (P01) + ~$0.15 (P02) + ~$0.30 (P03) + ~$0.32 (P04) + ~$0.31 (P05) + ~$0.48 (P06) + ~$0.17 (P07) + ~$0.18 (P07a so far, 0.95 VM h).
