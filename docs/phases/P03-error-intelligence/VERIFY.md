# P03 · VERIFY

Build: see git log (all runs recorded from a clean tree, env.json sentinel_git_dirty=false) · Image: evb-ast2600-p03d (sha256 prefix a4a7f4cd03bf; manifest evidence/P03/image-p03d.manifest, build log image-build-p03d.txt). Earlier runs on p03b were superseded. · Date: 2026-10-20 · Emulated, not real hardware.

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | E04 AMD CPER in Redfish, fields 100 % equal, raw bytes identical | `PHASE=P03 bench/run-story-evidence.sh stories/e04-amd-cper-redfish.yaml` | PASS: 10 comparisons (8 AMD section fields, severity, notification type/record length/record id) all equal; attachment sha256 equals sent record; Redfish entry JSON kept in redfish.jsonl | evidence/P03/final/e04-amd-cper-redfish |
| 2 | E05 fatal GPU memory error: one verdict "drain", hold set, ledger entries; firmware.activate deferred, then allowed after release | `…e05-fatal-drain.yaml` | PASS (ledger: 8 entries, 1 signed checkpoint verified) | evidence/P03/final/e05-fatal-drain, hbm-error-to-verdict |
| 3 | E05b corrected error → no hold | `…e05b-corrected-no-hold.yaml` | PASS (log-only, no hold, allow) | evidence/P03/final/e05b-corrected-no-hold |
| 4 | E27 edit / delete / truncate each flagged at the exact index; untouched ledger verifies | `…e27-ledger-tamper.yaml`, `e27b-ledger-delete`, `e27c-ledger-truncate` | PASS: edit→entry 1, delete→entry 1, truncate(keep 3)→entry 3; intact ledger verifies before each | evidence/P03/final/e27* |
| 5 | C++-written ledger verifies in Python; mutation kinds caught | `make test` | 102 passed, 1 skipped (66 in orchestrator after fixes plus C++-backed tests) | pytest (test_ledger_verify.py: 10 tests) |
| 6 | AMD decode parity C++ vs Python | `make test` (test_amd_decode_parity.py, test_cper_summary_parity.py) | PASS | pytest |
| 7 | C++ unit tests + fuzz under sanitizers | `make cpp-test`, `make cpp-sanitize` | 25 coordinator tests passed; 30,000 corrupted inputs, no crash | terminal output |
| 8 | Wire cross-check | `make verify P=03` | tshark and our decoder agree on 198 of 198 packets (9 captures) | evidence/P03/final/*/serial-a.pcap |
| 9 | Honesty labels | block.yaml status fields, audience notes | engine "built", enforcement "planned", software key, emulated; every event has a probe (validate-run VALID for all 7 runs) | runs |
| 9b | E05c: a host restart is refused by the BMC's own power manager while the hold is open | `…e05c-hold-blocks-reboot.yaml` | PASS: HTTP 503 and ledger decision `defer`; after release ledger decision `allow` | evidence/P03/final/e05c-hold-blocks-reboot |
| 9c | E05d: hold and key survive a Coordinator restart | `…e05d-hold-survives-restart.yaml` | PASS: hold still open, firmware.activate deferred, key file mode 600, ledger verifies | evidence/P03/final/e05d-hold-survives-restart |
| 9d | P01/P02 stories re-run on the P03 image | 10 stories | PASS (E03 needed a 2 s timeout, see LOG: the BMC now takes ~0.24 s per report) | evidence/P03-regression/final |
| 10 | Cost | docs/COST-LEDGER.md | ≈1.55 VM h ≈ $0.30 vs cap 6 h / $1.2 (estimate 2–4 h) | ledger |

## Not verified / carried over (these were in PLAN scope; dropping them needs Nurul's re-approval — see REPORT "Deviations")
- (moved to P04, mandatory, see BACKLOG) TUI live run (`sentinel tui stories/e05-fatal-drain.yaml`) needs an interactive terminal; not done in this session.
- Console ledger view: API tested on real evidence (3 tests) and the bundle builds; no Playwright test yet.
- Truncation is only caught because the laptop-side witness was pinned by the earlier good check (ADR 0013).

## Verifier subagent review
Subagent review found 20 points. Fixed: console showed a truncated ledger as verified and had an empty "previous" column (tests added); flagship lacked the "break it" part; exactly-one-verdict not asserted (now asserted) and duplicate trace events; severity/header fields not compared; silent no-op tamper; evidence from a dirty tree (guard added, all runs redone); doc errors (ADR 0012 hash/fail-closed wording, LOG, registers, glossary, nodes, upstream-status, manager log).
Accepted as known limitation / backlog: holds are in memory and lost on a daemon restart; key file chmod after write; dbus/journal/SSE hops not yet in the trace (the probes recorded them in raw files); no per-block tests/ folders; P01/P02 stories not re-run on the P03 image; p03b image manifest not saved; only one fatal-GPU rule keyed by severity+section type (text says "memory").

## Follow-up round (limits closed after the review)
Fixed and proven: holds restored from the ledger on restart (C++ test + E07), key file created 0600 (C++ test + E07 `stat`), reboot veto by the BMC itself (E06), verifier no longer crashes on malformed lines (5+1 tests), generic rule text, block contract/honesty test for every block, regression of the 10 earlier stories.
Still open on purpose: software signing key (hardware key = P06); firmware-activation enforcement (P07); fail-open when the Coordinator is down; `Release(who)` trusts the name given by a root caller; IPMI/root-shell paths are not gated. P04 must-do list: docs/BACKLOG.md.
