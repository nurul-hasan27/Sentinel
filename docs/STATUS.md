# Status (keep under 40 lines — loaded every session)

- Current phase: none open; P07 and P07a closed as prototypes in the emulator · Lifecycle - PROTOTYPE, built and verified in the emulator; exit criteria for production in docs/phases/P07-lifecycle/EXIT-CRITERIA.md; deviations await Nurul's per-item sign-off (open items: I²C failover flakiness -> P08; update-manager abort private)
- Approved phases: P00, P01, P02, P03, P04, P05, P06, P07, P07a, P07h (stage R1)
- Last closed phase: P07a (2026-10-27; tag phase-07a-done)
- Milestones: M1 (after P03) · M2 pitch cut (after P05) · M3 complete (after P09)
- Open decisions: see the latest PLAN.md "Questions for Nurul"
- Blockers: none
- P07a (approved 2026-10-22): built and demonstrated in the emulator; Nurul accepted the evidence per item on 2026-10-27 (criteria 1-5 in their stated limits, deviation f, H1; criterion 6 hardware rejected = not started); phase closed 2026-10-27: Part S (release list, update routes, activation permit, two-person hold release, off-box witness, bench BMC recovery, hardened lifecycle, timing) and H1 (blind window: E37 classic loses the host's work, E38 prepared 3/3 safe, E39 damaged image 3/3). Report: docs/phases/P07a-closure-and-bmc-update/REPORT.md; evidence in evidence/P07a and evidence/P07a-regression. Final images s10 / s10-hardened: all evidence stories pass (the I2C lane story `three-lane-failover` after a bench fix for a half-finished lane bring-up, cause inside mctpd not found). Not met: TPM key, real hardware recovery, finding F4, E39b.
- P07h (approved 2026-10-22): R1 reading done (docs/research/hitless/); waiting for Nurul's own stage approval for R2.
- P08 (planned 2026-10-27, waiting for Nurul's approval): docs/phases/P08-scale-and-power/PLAN.md (aggregation, peer failover, OpenMetrics, surge capping, carbon, drain-advisor stretch, carried I2C work; 12 questions). P07h stage R2 is Nurul's own command and can run alongside.
- Next action: Nurul decides what comes next (P08, or P07h stage R2 with his own command). After the project is complete: show it to the manager, then (D-014) ask the OpenBMC security list; test results of the carried staged-update patch and the private pldm notes wait for that. GATE: repo stays private. Open from P07a: hardware validation (criterion 6), TPM-held key, Redfish identity for hold release, finding F4, mctpd I2C stall cause, E39b.
- Cloud host: sentinel-vm DEALLOCATED. Spend ~$1.9 (P00) + ~$0.01 (P01) + ~$0.15 (P02) + ~$0.30 (P03) + ~$0.32 (P04) + ~$0.31 (P05) + ~$0.48 (P06) + ~$0.17 (P07) + ~$0.93 (P07a, 4.8 VM h).
