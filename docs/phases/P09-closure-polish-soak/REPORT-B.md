# P09 · Stage B report (polish, flagships, regression, soak, footprint, CVE triage, final report)

## In plain words
Stage B is built and checked in the emulator. The three flagship stories pass 9 of 9 runs. All earlier stories were re-run on the final images: 81 regression bundles pass (73 on s17, 8 on s17-hardened; e10u not counted) and all 39 Stage A and flagship bundles pass. The soak (planned 24 h, ran 21.9 h) ran 120 update, rollback and quarantine cycles and all passed, with no service restarts and no out-of-memory lines. **But the memory-growth check failed:** the Coordinator grows with every restart because it loads its whole evidence ledger into memory, and the ledger is never trimmed. Two other daemons also grow across restarts, for reasons I have not found. I did not move the 5 % limit after seeing the result. The recorder's own failing numbers: journald +145.95 % and rsyslog +53.8 % inside the idle boot. The CVE triage sorted 71 serious public advisories: 41 affected (by version), 12 fixed, 16 not affected with a reason, 2 open.

## What you now have
- Final report `docs/reports/FINAL-REPORT.md`, one-pager `docs/reports/P09-one-pager.md`, recording script `docs/reports/RECORDING-SCRIPT.md`, upstream table `docs/upstream-status.md`.
- Soak: `evidence/P09/soak/`. Footprint: `evidence/P09/footprint/footprint.json`. CVE triage: `evidence/P09/vex/`.
- ADRs 0050 (soak method) and 0051 (VEX method).

## Decisions for you (Nurul)
1. **Soak growth finding:** (a) accept it as a documented finding, which the final report already says; (b) add a ledger checkpoint or rotation, which is a new feature and needs a plan amendment and your approval first; (c) re-measure the idle growth without the recorder's own logins (about 5 h of Mac time). My recommendation: (a) now, (b) as a named follow-up.
2. **DEVIATIONS 1-26:** accept per item.
3. **lrzsz:** remove from the image? It is not needed by any feature. That needs a rebuild on the VM (about 1 VM hour, under $0.25).
4. A 4th attempt at the I²C stall: only on your go-ahead.
5. Then Stage C (hardware validation kit, dry-run on the emulator only).

## Not shown
Real hardware; I²C stall cause; hardened E24b/E39b; hardened RAM and CPU; reachability of the 41 affected advisories; the 104 findings below CVSS 7.
