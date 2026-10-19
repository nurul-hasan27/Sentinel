# P01 · LOG (newest at the bottom)

## 2026-10-20 · T1 image copied to Mac
Type: discovery
VM started 21:03Z, image (64 MiB) copied, hash matches P00 env.json, VM deallocated 21:04Z (~1.5 min, ≈ $0.005). Image lives in gitignored bench/.cache/.
Worth showing in "What it took"? no

## 2026-10-20 · T2 Mac boots the image in 40 s
Type: discovery
Homebrew QEMU 11.1.2 (TCG) boots our evb-ast2600 image to Redfish ServiceRoot 200 in 40 s with XIP off — faster than the cloud VM's x86 QEMU 8.2.2 (~86 s to login). So the whole demo bench can run on the Mac; no VM hours needed in P01. Sockets in /tmp/sentinel (macOS path-length limit).
Mistake: used `timeout` (not on macOS); removed. Time lost: 1 min.
Worth showing in "What it took"? yes (de-risked the biggest plan risk)

## 2026-10-20 · T3-T4 Python project and trace schema
Type: decision
venv (not uv; uv not installed, no need) with pinned `orchestrator/requirements.lock` (46 packages, venv 91 MB). Trace schema v1 + validator done; 7 pytest tests green (valid event, missing source, bad kind, unknown probe, bad bytes, extra field, time backwards/sample in live run). ADR 0004.
Worth showing in "What it took"? no

## 2026-10-20 · T5-T6 block manifests and story validation
Type: decision
Added optional `outputs` to the block manifest and a story `expect` form `{key, equals|contains|gte}` checked against a block's declared outputs (DEMO_SYSTEM's `expect: check:` form needs check blocks, which arrive in P02+). 14 pytest tests green incl. unknown block, bad param, unmet requires, planned block refused.
Worth showing in "What it took"? no

## 2026-10-20 · T7 SDK, runner, bundle writer, CLI
Type: decision
Added Emitter (the single place events are created; rejects schema-invalid or sample events in live runs), SDK (Block/Context/Assertion), runner (story → blocks → bundle: trace.jsonl, story.resolved.yaml, env.json, result.json, summary.md), CLI (blocks, validate, validate-run, run, replay). A failing block is recorded as a result (status fail) and stops the run instead of crashing. 17 pytest tests green. `pip install -e .` needed a setuptools package-dir mapping (orchestrator/ holds the package).
Worth showing in "What it took"? no

## 2026-10-20 · T8-T9 probes, bench, four blocks, hello-bmc live
Type: discovery
- hello-bmc passed live on the Mac (46 s boot): 30 trace events from probes emulator (8), dbus (12), redfish (1), orchestrator (9 step markers); raw files: 612 serial lines, 59 dbus, 6 journal, 1 qmp, 1 redfish. `sentinel validate-run` VALID.
- Finding: stock evb-ast2600 has NO hardware sensors (Redfish Chassis empty). Changed `observe/sensor-read` to read the BMC's own HealthMon metrics over D-Bus. Honest label kept in README.
- Finding: BusyBox `head`/no `timeout` on the BMC; use plain commands. busctl and journalctl are real systemd 261 tools.
- Mistake: first D-Bus mapping rule matched every systemd unit ("ActiveState"), flooding the trace; tightened to `/xyz/openbmc_project/state/`.
- Not yet exercised live: bmc-reboot (README says so).
- Probe fixtures in orchestrator/tests/fixtures are recordings of this real run.
Worth showing in "What it took"? yes (sensor surprise, noisy D-Bus rule)

## 2026-10-20 · T10-T11 replay, asciinema recording, Textual UI
Type: error + decision
- Replay reads trace.jsonl through one `load_events`; test proves replay text == live text. Each run bundle now also holds `terminal.cast` (asciinema v3).
- Error: Textual UI crashed with `MarkupError: Expected markup value` on real D-Bus lines containing `["org.freedesktop…", {…}]`. Cause: dynamic text passed as Rich/Textual markup; escaping helpers still failed on these strings. Fix: render with Rich `Text` objects (no markup parsing). Time lost: ~15 min. Lesson: never feed probe text to markup.
- Pilot test replays the real 30-event trace and checks steps/keys.
Worth showing in "What it took"? yes

## 2026-10-20 · T12 FastAPI + WebSocket server
Type: decision
Endpoints: blocks, nodes, stories (list/get/save with validation), validate, runs, run trace, raw record by ref (source drawer), POST /api/run (one live run at a time, 409 otherwise), WS live and replay streams. Path-traversal guarded by a strict name pattern. Binds 127.0.0.1 only (`sentinel serve`). 4 pytest tests incl. replay stream equals stored trace. httpx deprecation warning from starlette TestClient noted (scout flagged it; harmless).
Worth showing in "What it took"? no

## 2026-10-20 · T13-T14 web console and UI tests
Type: error + decision
- Console built: picker, journey player (React Flow diagram from trace + hop list + plain/engineering toggle + source drawer + LIVE/REPLAY badge), evidence summary, composer (palette, live validation, save, run), six canvas screens shown as clearly PLANNED. Tokens (light/dark, plane colours, Inter/JetBrains Mono) taken from Nurul's design canvas.
- Bug 1: Playwright fixture path relative to wrong cwd (tests saw no runs). Fixed.
- Bug 2: diagram zoomed into 2 nodes (fitView ran once on empty graph) and live vs replay screenshots differed (24 KB vs 36 KB). Fixed by remounting the flow when the node count changes. After the fix the live and replay screenshots match.
- Live test drives the REAL bench through the browser: hops identical live vs replay (text equal, screenshot within 2% pixels), every hop names a real probe.
- Honesty tests: banner on every screen; planned screens labelled; SAMPLE watermark for fixtures only; Emitter refuses missing source and sample events in live runs (pytest).
- Pruned old Playwright browsers (chromium/headless 1148, ffmpeg 1010) as agreed: cache 1.0 GB → see ledger below.
Worth showing in "What it took"? yes (screenshot mismatch exposed a real UI bug)

## 2026-10-20 · Verifier fixes and live proofs
Type: error + discovery
- Verifier found `..` accepted by the server name guard (reads outside runs/, 500 on /api/stories/..). Fixed: names `.`/`..`/`..*` rejected; test added. The validate endpoint wrote `.validate.yaml` into the runs folder (and it got committed); now uses a temp file.
- `bmc-reboot` proven live: hard reset 67.5 s, graceful 80.3 s, Redfish 200 after each (story reboot-check). Clock offset BMC vs host measured: -37 s (BMC clock is behind; trace uses host time).
- SSE: `GET /redfish/v1/EventService/SSE` = 404 on our image → SSE probe deferred (see PLAN amendments).
- Earlier run `runs/20261019T212034` (no result.json) was a Playwright attempt whose assertion failed early; the test ended and I stopped QEMU while the run was in progress. Harmless; no code fault.
- Playwright flake: `getByText("finished")` also matched hop text "…finished starting…" (strict-mode violation). Fixed with a test id. Full suite: 8 passed (evidence/P01/playwright.txt).
- Removed dead `--speed` from `run`; env.json is rewritten at run end so it carries the clock offset.
Worth showing in "What it took"? yes (the verifier caught a real path-traversal gap)
