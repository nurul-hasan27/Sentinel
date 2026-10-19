# P01 · Demo spine — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-20

## Amendments (2026-10-20, found while building; CONFIRMED by Nurul in chat 2026-10-20; deferred items tracked in docs/BACKLOG.md)
- **SSE probe (task 8) not built.** Evidence: `GET /redfish/v1/EventService/SSE` returns HTTP 404 on our image (bmcweb has no SSE route in this build). Deferred until an image exposes it (P03+). Redfish is read by GET only; the `redfish` probe records every real exchange.
- **`observe/sensor-read` params** changed from `path, count` to `metric` read over D-Bus: the stock board has no hardware sensors (Redfish `Chassis` empty).
- **`wait_until` story step, `--speed` on `run`, and a web "Next" step button deferred** (terminal `--step` and TUI `n` exist; web console has no step gate yet). `--speed` now only applies to `replay`.
- **env.json:** now records the BMC clock offset (measured over SSH, seconds resolution); image hash and Sentinel git SHA/dirty flag already present; a `dirty` tree means the bundle is not tied to one commit.
- **Added:** `stories/reboot-check.yaml` (exercises `system/bmc-reboot` live), `make bench-up-local|bench-down-local|smoke-local`.

## 1. In plain words
P01 builds the "show your work" engine before any feature exists. You will write a short story file ("boot the BMC, ask it for its sensors"), run it, and watch every step live in the terminal and in a web page: what was sent, what came back, in plain words and engineering detail. The same run is saved, so it can be replayed later and look identical. All of it runs on your Mac using the image we already built, so it uses **no VM hours** after one short VM start to copy the image.

## 2. Scope
In scope: C4 (operator view, basic), C1 completion (bench runs on Mac), demo system per docs/DEMO_SYSTEM.md: trace schema v1 + validator, SDK, runner, probes (journal, dbus, redfish, qmp, ssh), normalizer, run bundles, `sentinel` CLI, Textual terminal UI, web console skeleton (scenario picker, journey player, evidence view, basic composer, live + replay), four blocks, story `hello-bmc`.
Out of scope (later phases): wire probe and tshark cross-check (P02), Bug-vs-fix, Break-it, impact calculator, presenter polish (P09), all feature blocks.
Honest labels: everything shown is an emulated BMC. Blocks `status: built`; console screens not yet built are shown as `planned`.

## 3. What already exists (scout report 2026-10-20)
| Need | Found | Decision | Reason |
|---|---|---|---|
| Python stack | textual 8.2.8, fastapi 0.149, uvicorn 0.54, websockets 17.3, pydantic 2.14, jsonschema 4.26, PyYAML, asyncssh 2.24, pytest 9.1, pytest-asyncio 1.4 — all install as arm64 wheels on Py 3.14 (verified) | reuse | no building needed; venv ≈ 100 MB |
| QMP client | `qemu.qmp` 0.0.6 (QEMU project) | reuse (check license before use) | asyncio, official |
| Front end | @xyflow/react 12.12, react 19.3, vite 8.3, typescript 7.0, lucide-react 1.59, playwright 1.64 — build verified on Node 24.7; node_modules ≈ 140 MB; Chromium already cached | reuse | matches DEMO_SYSTEM §8; TS7 needs `vite-env.d.ts` |
| Trace format | CloudEvents / OpenTelemetry logs / asciinema v3 | new `sentinel.trace/v1`, with documented field mapping to CloudEvents/OTel; asciinema v3 for terminal recordings in bundles | no standard fits per-hop plain+engineering text; stay aligned |
| Redfish events | bmcweb SSE `GET /redfish/v1/EventService/SSE` (basic auth, resume via Last-Event-Id) | reuse | but stock image may emit nothing: see risks |
| On-BMC probes | systemd `busctl monitor --json=short`, `journalctl -f -o json` present in image | reuse | not run live yet |
| QEMU on Mac | QEMU 11.1.2 has ast2600-evb, TCG only, QMP works; unix-socket paths must be < ~100 bytes (use /tmp/sentinel) | integrate | Mac boot time of our image UNVERIFIED — first task |
Upstream to avoid duplicating: Gerrit 78481 (DBus event → Redfish MessageID, open), 94300 (event log position).

## 4. Design
- **Everything on the Mac.** QEMU runs locally (`-M ast2600-evb`, ports 2222/2443 forwarded, QMP + serial as unix sockets in `/tmp/sentinel/`). The image (64 MiB, gitignored) is copied once from the VM.
- **Orchestrator** (`orchestrator/`, Python asyncio): `sdk` (Block base class), `runner` (validate → resolve vars → run blocks → collect), `probes/*`, `normalizer` + `mappings/*.yaml`, `bundle` writer, `cli`, `tui` (Textual), `server` (FastAPI + WebSocket).
- **Probes** read the real system: journal and dbus over SSH into the emulated BMC (asyncssh), Redfish via HTTPS GET/SSE, QMP for VM events. Blocks emit only orchestrator events. Live mode rejects any event without `source.probe`.
- **Replay** reads `runs/<id>/trace.jsonl`; the console and TUI use one event stream interface for live and replay.
- **Console** (`console/`, Vite+React+TS): scenario picker, journey player (node diagram via @xyflow/react using `docs/nodes.yaml`), evidence view, source drawer, basic composer (palette from block manifests, JSON-Schema forms, requires/provides errors), LIVE/REPLAY badge, "emulated, not real hardware" banner. Layout follows your design canvas (needs exports: see questions).
- Data flow:
```mermaid
flowchart LR
  S[story.yaml] --> R[runner] --> B[blocks]
  B --> Q[QEMU BMC on Mac]
  Q --> P[probes: ssh journal/dbus, redfish, qmp]
  P --> N[normalizer] --> T[trace.jsonl + bundle]
  T --> TUI[terminal UI]
  T --> WS[WebSocket] --> C[web console]
  T --> RP[replay]
```
- New trace nodes: `qemu-host`, `bmc-ssh`, `journal`, `dbus` added to `docs/nodes.yaml`.
- Credentials: dev-only defaults of the emulated image, read from `bench/dev-credentials.yaml` (localhost only, never real accounts).

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status |
|---|---|---|---|---|
| system/bmc-boot | system | timeout_s=300, execute_in_place=false | — → bmc.running | built |
| system/bmc-reboot | system | mode=graceful\|hard | bmc.running → bmc.running | built |
| observe/sensor-read | observe | path (Redfish), count | bmc.running → sensor.value | built |
| observe/redfish-get | observe | uri | bmc.running → redfish.response | built |
Plus story-control steps `pause`, `wait_until`. Story: `stories/hello-bmc.yaml`.

## 6. Tasks in order (one commit each; Mac only unless stated)
1. **Image to Mac** (VM start ≈ 10 min, ≈ $0.05): `az vm start`, scp the `.mtd` (64 MiB) into `bench/.cache/`, `az vm deallocate`. Check: sha256 equals `evidence/P00/env.json`.
2. **Mac boot test**: script boots image in QEMU 11 with `/tmp/sentinel` sockets, measures boot-to-Redfish. Check: ServiceRoot 200 locally; time recorded. Timebox 3 attempts (try `execute-in-place`); fallback: run the bench on the VM and keep everything else on the Mac.
3. Python project setup (`uv` or venv, pinned lockfile), `make test`, pytest running. Check: `make test` green.
4. Trace schema v1 (JSON Schema) + validator + CloudEvents/OTel mapping doc. Check: valid sample passes; 5 invalid samples rejected with clear messages.
5. Block manifest schema + loader + `sentinel blocks`. Check: lists 4 blocks.
6. Story schema + `sentinel validate` incl. requires/provides and var substitution. Check: broken story rejected naming step and reason.
7. SDK + runner (async, `--step`, `--speed`), run bundle writer + `env.json` (git SHAs, image hash, QEMU version, clock offset).
8. Probes: qmp, redfish (GET + SSE), ssh journal, ssh dbus; normalizer + mapping rules; unmapped records kept raw. Check: each probe unit-tested against recorded fixtures AND one live check against the booted BMC.
9. Four blocks + `hello-bmc` story + READMEs (plain + engineering). Check: `sentinel run stories/hello-bmc.yaml` passes; ≥ 95% of events carry a probe source, 100% for live-mode events.
10. Replay: `sentinel replay <run>`; asciinema v3 recording stored in bundle. Check: replayed event stream byte-identical to live trace.
11. Textual UI (steps, live log plain + eng lines, hop detail). Check: Textual pilot test.
12. FastAPI + WebSocket server (live and replay).
13. Web console skeleton per canvas. Check: Playwright run.
14. Live vs replay screenshot comparison (same journey rendered), honesty checks (no probe → refused; SAMPLE watermark on fixtures).
15. Docs: ADRs (stack, trace schema, Mac-local bench), glossary terms, reuse register, STATUS; VERIFY, verifier agent, REPORT.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion | Evidence |
|---|---|---|---|
| Mac bench boots our image | `make bench-up-local && make smoke-local` | ServiceRoot 200; boot time recorded | evidence/P01/boot.txt |
| hello-bmc live | `sentinel run stories/hello-bmc.yaml` | all expectations pass; bundle written | runs/ → evidence/P01/ |
| Replay equals live | `sentinel replay` vs live bundle | same journey; Playwright screenshots equal within tolerance | evidence/P01/shots/ |
| Probe provenance | `sentinel validate-run` | 100% of live events have `source.probe` | validate-run output |
| Validator | pytest | broken story and broken trace rejected with clear message | pytest report |
| Console | Playwright | picker, journey, evidence, composer render for live and replay | screenshots |
| Honesty | pytest | planned block refuses to run; fixture shows SAMPLE | pytest report |
| Cost | COST-LEDGER | VM hours this phase ≤ 0.5 h | ledger |

## 8. Demo story
`stories/hello-bmc.yaml`: "Watch the BMC boot and answer its first Redfish request, step by step." Steps: bmc-boot (serial/QMP/journal events appear as it boots) → redfish-get ServiceRoot → sensor-read → pause with a talking point. Runnable with `--step`. Note: the stock image may not emit Redfish SSE events on its own; the story uses real GETs and journal/dbus activity and, if needed, bmcweb's `SubmitTestEvent` clearly labelled as a *stimulus*, not an incident.

## 9. Documentation outputs
Block READMEs (4), ADR-0004 trace schema, ADR-0005 Mac-local bench, ADR-0006 web stack confirmation, glossary additions (block, story, probe, run bundle, trace), devlog, LOG/VERIFY/REPORT.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Image boots too slowly or not at all on Mac QEMU 11 | medium | `execute-in-place`; else run bench on VM, UI on Mac over SSH tunnel | 3 attempts |
| Stock image emits no SSE events | high | rely on GET + journal/dbus probes; SubmitTestEvent as labelled stimulus | 1 h |
| 8 GB Mac strained by QEMU + Vite + Chromium | medium | run one at a time; Playwright headless; close apps | — |
| Console design canvas not available | medium | build from DEMO_SYSTEM text, restyle later | — |
| TypeScript 7 tooling gaps (eslint) | low | pin TS 5.x | 30 min |
| Scope creep in console | high | only the screens listed in §2; rest `planned` | — |

## 11. Effort and cloud cost estimate
~5–7 working days of build. Cloud: ≈ 0.2 VM hours (image copy) ≈ $0.05. Mac disk: venv ≈ 100 MB, node_modules ≈ 140 MB, image 64 MiB, runs/ small; Playwright browsers already cached (stale ~450 MB can be pruned).

## 12. Questions for Nurul
1. ANSWERED 2026-10-20: canvas link given (https://claude.ai/artifact/GxDMyeApbqCkXzrLYqm1FS); it holds 9 artboards (Main, Journey, Compare, BreakIt, Evidence, Effort, Impact, Data, Presenter; ~450 KB HTML). Task 13 reads them via the Artifact tool into the scratchpad (not the repo) and matches layout/tokens. Original question: share exports/screenshots of your design canvas "Sentinel Platform · Glass-Box Demo Console" (needed for task 13). OK to start without it and restyle?
2. Confirm web stack: FastAPI + Vite/React/TS + @xyflow/react + Playwright (recommended).
3. OK to pull the image to your Mac (one short VM start, ≈ $0.05)?
4. OK to prune old Playwright browsers (~450 MB) if disk gets tight?
