# Nurul's decisions for P09 Stage B (2026-10-31), as recorded
1. **Memory-growth failure:** accepted as a documented finding. The 5 % limit is not changed. Named follow-up: P09-F1 ledger checkpointing or rotation, subject to a separate plan amendment (`AMENDMENT-1-ledger-rotation.md`, needs Nurul's approval; nothing built).
2. **Deviations 1-26:** accepted, each with the justification in its row of DEVIATIONS.md. **27-36 are not yet accepted** (27-33 opened by the Stage B review; 34-36 by Stage C).
3. **`lrzsz`:** no rebuild; recipe line only, unverified (DEVIATIONS 34). Still listed as a known gap in the final report.
4. **4th I²C stall attempt:** not made. The cause stays "not found".
5. **Stage C:** hardware kit and emulator dry run only. Criterion 6 stays "Not started".
Limits that stay in every report: no real-hardware validation; no resolved I²C root cause; no confirmed exploitability of any CVE (41 are "affected by version", reachability untested).

## Update 2026-11-02 (Nurul, in chat: "ok whatever done.. done.. close and merge everything together")
- **Deviations 27-37: accepted as recorded** in DEVIATIONS.md (update 2026-11-02 table), including the items marked partly / not resolved (11, 14, 27, 31, 32, 33). Nurul chose to close rather than redo them.
- P09 closes on this acceptance. The ledger-rotation code is an ancestor of main (branch p09-f1-ledger-rotation) but is NOT in any built image (s17, s19) and its soak did not pass; the growth-check failure stays a documented finding.
