# P01 · VERIFY

Build: see `git log` (phase-01 commits) · Image sha256 fc98dcb402c14cad867938290c9cad8b98760f1a6a6ede563338b780c8bdee11 · Date: 2026-10-20

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | Mac bench boots our image | `make bench-up-local && make smoke-local` | PASS: ServiceRoot 200, boot-to-Redfish 40 s and 46 s (two runs), XIP off | evidence/P01/boot.txt |
| 2 | hello-bmc live | `sentinel run stories/hello-bmc.yaml`; also `SENTINEL_LIVE=1 pytest test_live_hello.py` | PASS: all expectations met, bundle written (boot_seconds 45.0) | evidence/P01/run-hello-bmc/ |
| 3 | Replay equals live | pytest `test_replay_equals_live_and_cast`; Playwright `live.spec.ts` (real bench via browser, then replay of that run) | PASS: replay text == live text; hop lists identical; flow-diagram screenshots within 2 % pixel tolerance | evidence/P01/shots/journey-live.png, journey-replay.png |
| 4 | Probe provenance | `sentinel validate-run` | PASS: 19 of 19 live events carry a `source.probe` (9 are orchestrator step markers, 10 come from emulator/dbus/redfish probes) | evidence/P01/validate-run.txt |
| 5 | Validator | `sentinel validate` on broken stories; pytest | PASS: unmet requires and out-of-range parameter rejected with step and reason; broken trace events rejected | evidence/P01/validator.txt, pytest.txt |
| 6 | Console | Playwright `fast.spec.ts` (fixture runs) + `live.spec.ts` | PASS: 5 + 1 tests: picker, journey, evidence, composer validation, planned screens | LOG T14 |
| 7 | Honesty | pytest + Playwright | PASS: Emitter refuses missing source / sample events in live; SAMPLE watermark only on fixture; planned block refused; banner on every screen | test_runner.py, fast.spec.ts |
| 8 | Cost | docs/COST-LEDGER.md | PASS: VM 0.03 h (≈ $0.01) vs limit 0.5 h | COST-LEDGER.md |

Test totals: `make test` → 30 passed, 1 skipped (live test, run separately and passed). Playwright → 6 passed.

## Known gaps (stated, not hidden)
- `system/bmc-reboot` is built but has NOT been exercised live (README says so).
- `--step` works in the terminal runner (Enter) and TUI (n key, not exercised live); the web console has no "Next" button yet.
- The TUI live mode was not run end to end; only replay was tested (Textual pilot).
- No Redfish SSE probe yet: the stock image emits no events on its own; Redfish is read by GET only.
- Six canvas screens are PLANNED; presenter mode, bug-vs-fix, break-it not built.
- Plan check "100 % of events from probes": the 9 orchestrator markers describe the runner's own steps, not BMC data, and are labelled `orchestrator`.

## Verifier subagent review
(pending)
