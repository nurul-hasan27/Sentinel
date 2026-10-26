# Status (keep under 40 lines — loaded every session)

- Current phase: P07a (built, awaiting acceptance; see below) after P07 · Lifecycle - PROTOTYPE, built and verified in the emulator; exit criteria for production in docs/phases/P07-lifecycle/EXIT-CRITERIA.md; deviations await Nurul's per-item sign-off (open items: I²C failover flakiness -> P08; update-manager abort private)
- Approved phases: P00, P01, P02, P03, P04, P05, P06, P07, P07a, P07h (stage R1)
- Last closed phase: P06 (2026-10-22)
- Milestones: M1 (after P03) · M2 pitch cut (after P05) · M3 complete (after P09)
- Open decisions: see the latest PLAN.md "Questions for Nurul"
- Blockers: none
- P07a (approved 2026-10-22): built and demonstrated in the emulator, awaiting independent verifier check and Nurul's acceptance: Part S (release list, update routes, activation permit, two-person hold release, off-box witness, bench BMC recovery, hardened lifecycle, timing) and H1 (blind window: E37 classic loses the host's work, E38 prepared 3/3 safe, E39 damaged image 3/3). Report: docs/phases/P07a-closure-and-bmc-update/REPORT.md; evidence in evidence/P07a and evidence/P07a-regression. Final images s10 / s10-hardened: all evidence stories pass except `three-lane-failover` (I2C lane story: same image passes 2/6 to 7/8 depending on the session; no P07a change implicated; 90 s settle in the story helps). Not met: TPM key, real hardware recovery, finding F4, E39b.
- P07h (approved 2026-10-22): R1 reading done (docs/research/hitless/); waiting for Nurul's own stage approval for R2.
- Next action: Nurul reads docs/phases/P07a-closure-and-bmc-update/REPORT.md (and P07's) and accepts or rejects the evidence per item. After the project is complete: show it to the manager, then (D-014) ask the OpenBMC security list; test results of the carried staged-update patch and the private pldm notes wait for that. GATE: repo stays private.
- Cloud host: sentinel-vm DEALLOCATED. Spend ~$1.9 (P00) + ~$0.01 (P01) + ~$0.15 (P02) + ~$0.30 (P03) + ~$0.32 (P04) + ~$0.31 (P05) + ~$0.48 (P06) + ~$0.17 (P07) + ~$0.93 (P07a, 4.8 VM h).
