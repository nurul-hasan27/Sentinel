# P09 closure report (2026-11-02)
**Plain English.** P09 is closed on Nurul's acceptance. In the emulator, Sentinel now covers the Stage A closures (resume after a failed update, a TPM-sealed key, power on D-Bus, lane re-discovery, takeover with the hold kept), three flagship stories, a 120-cycle soak, a CVE triage of 71 advisories, a hardware test kit (emulator dry run only) and a replay console. Nothing here was tested on real hardware.

**Honest limits (accepted by Nurul):** soak memory-growth check FAILED (Coordinator keeps the ledger in RAM; fix code is on main but in no image); I²C stall cause not found (3 attempts, 11 of 20 runs stalled); CVE reachability untested; live-BMC OpenMetrics check, hardened E39b/flagship runs and one glibc CVE difference not done; footprint block not used in a story; live Playwright covers 6 screens; five old test numbers have no saved log.

**Latest checks:** `make test` 696 passed / 2 skipped (evidence/P09/deviations/final-suites/make-test-full-2026-11-02.log); Playwright fast 30/30, static 10/10; C++ sanitizers 156/156; tsc clean.
Details: REPORT-A.md, REPORT-B.md, REPORT-C.md, DEVIATIONS.md, VERIFY.md, DEVIATION-WORK.md.
Cost: ~$0.8 (Stage A) + ~$0.01 (B) + ~$1.0 (deviation work, ~5.1 VM h). VM deallocated.
