# Nurul's decisions for P09 Stage B (2026-10-31), as recorded
1. **Memory-growth failure:** accepted as a documented finding. The 5 % limit is not changed. Named follow-up: P09-F1 ledger checkpointing or rotation, subject to a separate plan amendment (`AMENDMENT-1-ledger-rotation.md`, needs Nurul's approval; nothing built).
2. **Deviations 1-26:** accepted, each with the justification in its row of DEVIATIONS.md. **27-36 are not yet accepted** (27-33 opened by the Stage B review; 34-36 by Stage C).
3. **`lrzsz`:** no rebuild; recipe line only, unverified (DEVIATIONS 34). Still listed as a known gap in the final report.
4. **4th I²C stall attempt:** not made. The cause stays "not found".
5. **Stage C:** hardware kit and emulator dry run only. Criterion 6 stays "Not started".
Limits that stay in every report: no real-hardware validation; no resolved I²C root cause; no confirmed exploitability of any CVE (41 are "affected by version", reachability untested).
