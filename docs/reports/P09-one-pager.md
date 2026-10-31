# Sentinel · one page for the manager (final)
**Banner: emulated, not real hardware. Public specs and code only.**

**The question:** can an open BMC stack handle a leak, a lying device, a bad update and a rack of BMCs safely, and show it step by step?

| Capability | What we showed (live, emulator) | Number |
|---|---|---|
| Leak, hold, two-person release | valve closes, hold opens, release needs two different logged-in people | E32b 3 of 3 |
| Update that survives a reboot | the BMC restarts mid-update and the update resumes | E31e 3 of 3 |
| Backup BMC updated first | partner takes over with the hold open | E39b 3 of 3, about 18 s of 20 s |
| Ledger key in a TPM | no clear key on disk; BMC refuses to sign without it | E42 6 of 6 |
| Everything older, re-run | all earlier stories on the final images | 81 regression + 39 Stage A/flagship bundles pass |
| Soak | update, rollback, quarantine cycles | 120 of 120 pass in 21.9 h (planned 24 h); **memory-growth check failed** (ledger kept in memory) |
| Known public bugs | 71 serious advisories sorted | 41 affected, 12 fixed, 16 not affected, 2 open |

**Honest limits:** emulator timings; our own failover prototype; software TPM; I²C stall cause not found; growth finding not fixed; no hardware yet.
**Ask:** accept Stage B per item; then the hardware kit (Stage C); then the OpenBMC security list (D-014).
Details: `docs/reports/FINAL-REPORT.md`.
