# P01 · VERIFY

Build: see `git log` (phase-01 commits) · Image sha256 fc98dcb402c14cad867938290c9cad8b98760f1a6a6ede563338b780c8bdee11 · Date: 2026-10-20

| # | Check (PLAN §7) | Command | Result | Evidence |
|---|---|---|---|---|
| 1 | Mac bench boots our image | `make bench-up-local && make smoke-local` | PASS: ServiceRoot 200, boot-to-Redfish 40 s and 46 s (two runs), XIP off | evidence/P01/boot.txt |
| 2 | hello-bmc live | `sentinel run stories/hello-bmc.yaml`; also `SENTINEL_LIVE=1 pytest test_live_hello.py` | PASS: all expectations met, bundle written (boot_seconds 45.0) | evidence/P01/run-hello-bmc/ |
| 3 | Replay equals live | pytest `test_replay_equals_live_and_cast`; Playwright `live.spec.ts` (real bench via browser, then replay of that run) | PASS: replay renders the same text as live (pytest); hop lists identical and flow-diagram screenshots within 2 % pixel tolerance (Playwright). Not a byte comparison of two separate live runs; the replay API returns exactly the stored trace (test_server) | evidence/P01/shots/journey-live.png, journey-replay.png |
| 4 | Probe provenance | `sentinel validate-run` | PASS: 19 of 19 live events carry a `source.probe` (9 are orchestrator step markers, 10 come from emulator/dbus/redfish probes) | evidence/P01/validate-run.txt |
| 5 | Validator | `sentinel validate` on broken stories; pytest | PASS: unmet requires and out-of-range parameter rejected with step and reason; broken trace events rejected | evidence/P01/validator.txt, pytest.txt |
| 6 | Console | Playwright `fast.spec.ts` (fixture runs) + `live.spec.ts` | PASS: 8 tests: picker, journey, evidence content, composer validation, planned screens, live-then-replay | evidence/P01/playwright.txt, shots/ |
| 7 | Honesty | pytest + Playwright | PASS: Emitter refuses missing source / sample events in live; SAMPLE watermark only on fixture; planned block refused; banner on every screen | test_runner.py, fast.spec.ts |
| 8 | Cost | docs/COST-LEDGER.md | PASS: VM 0.03 h (≈ $0.01) vs limit 0.5 h | COST-LEDGER.md |

Test totals: `make test` → 34 passed, 1 skipped (the live pytest, run separately and passed). Playwright → 8 passed (7 fixture-backed + 1 live-vs-replay on the real bench).

## Known gaps (stated, not hidden) — see also PLAN "Amendments"
- Redfish SSE probe not built: the endpoint returns 404 on our image. Redfish is read by GET only.
- `wait_until` story step not implemented; `--speed` applies to `replay` only; web console has no "Next" step button (terminal `--step` and TUI `n` exist; TUI live mode was not run end to end, only replay via Textual pilot).
- `observe/sensor-read` reads BMC health metrics over D-Bus (the stock board has no hardware sensors).
- Six canvas screens are PLANNED (bug-vs-fix, break-it, what-it-took, impact, data contract, presenter).
- 19/19 events carry a `source.probe` by construction (schema requires it); 9 of them are orchestrator step markers, not BMC data, and are labelled so.
- Probe tests use recordings of real output (fixtures) plus live runs; qmp contributes only `query-status`; the evidence run has 5 journal records.
- Evidence bundle env.json says `sentinel_git_dirty: true`: the run was made on a working tree with uncommitted changes.
- Boot/reboot timings are emulated on an M1 Mac, not hardware.

## Verifier subagent review
Verifier (2026-10-20): 2 blocking, 8 should-fix.
- Blocking 1 (undocumented departures from the plan): documented as PLAN Amendments; **awaiting Nurul's confirmation**.
- Blocking 2 (no console evidence): Playwright output and screenshots saved; Evidence content and picker/composer tests added.
- Fixed: path guard for `..`, leftover validate file, `bmc-reboot` proven live (story reboot-check), probe parse + mapping tests, replay wording, journal capture in evidence, clean-room and reuse-register corrections, clock offset recorded, dead `--speed` removed, STATUS updated.
- Accepted limits: WebSocket Origin not checked (localhost-only bind); per-block unit tests are covered by fixtures and live stories rather than one test file per block.
