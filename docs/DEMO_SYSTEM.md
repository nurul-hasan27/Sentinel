# Demo system — blocks, stories, traces, console

The demo system is not a slideshow. It is a **test harness that narrates itself**.
The same machinery runs automated tests (pass/fail) and live demos (visual).
Build it in Phase P01, before any feature, so every later feature plugs into it.

## 1. The idea in one picture

```
  story.yaml ──► runner ──► blocks ──► real bench (QEMU BMC + host emulators)
     ▲             │                         │
     │             │      probes tap the real system (wire, D-Bus, journal,
  composer        │      Redfish SSE, QMP, emulator logs)
  (web UI)        ▼                         ▼
               trace events (one JSON line per hop) ──► run bundle on disk
                     │                                  │
                     ├──► terminal UI (text, live)       └──► replay later
                     └──► web console (diagrams, live)
```

- A **block** is one Lego piece: a device, a fault, a stimulus, a check, or a system action.
- A **story** is an ordered list of blocks with variables. Nurul writes or composes it.
- The **runner** checks the story fits together, runs it, and collects evidence.
- **Probes** read what the real system actually did. They are the only source of
  data in a live run.
- Every run produces a **run bundle**. Replays read the bundle; nothing is re-faked.

## 2. Block contract
Location: `blocks/<plane>/<block_id>/` with:
- `block.yaml` — the manifest (below)
- `block.py` — implementation using the SDK (`sentinel.sdk.Block`)
- `README.md` — from `docs/templates/BLOCK.md` (plain + engineering + diagram)
- `tests/` — unit test plus at least one scenario test

`block.yaml`:
```yaml
id: signal/cper-replay            # <plane>/<name>
version: 1
plane: signal                     # core|signal|trust|shield|lifecycle|facility|scale
kind: stimulus                    # device|fault|stimulus|check|system|observe
status: built                     # built|prototype|planned  (shown in every UI)
features: [S4]                    # inventory IDs from PROJECT_BRIEF
title_plain: "Make the GPU report an error"
summary_plain: "The fake GPU sends a standard incident report to the BMC."
analogy: "Like a smoke detector calling the building's night guard."
summary_eng: "Encodes a CPER record (libcper generator) into a PLDM PlatformEventMessage (CPEREvent, class 0x07) and sends it over the active MCTP lane."
params:                           # JSON Schema; defaults required
  record: {type: string, enum: [hbm_uncorrectable, pcie_aer, cache_corrected], default: hbm_uncorrectable}
  count:  {type: integer, minimum: 1, default: 1}
requires: [bmc.running, device.accelerator]   # capabilities that must already exist
provides: [cper.sent]
nodes: [emu-gpu, lane-active, mctpd, pldmd]   # diagram nodes this block touches (docs/nodes.yaml)
probes: [wire, journal, dbus]
expects:                          # default checks; stories can override
  - check: signal/cper-stored
    within_s: 5
reuse: [libcper generator, libpldm encoders]  # mirrors docs/reuse-register.md
```

SDK interface (Python, asyncio):
```python
class Block:
    async def setup(self, ctx, params): ...     # prepare, never fake results
    async def run(self, ctx, params): ...       # act on the real bench
    async def verify(self, ctx, params) -> list[Assertion]: ...
    async def teardown(self, ctx, params): ...
# ctx gives: bench handles (ssh, qmp, redfish, emulators), probe streams,
# ctx.emit(...) for orchestrator events, ctx.capabilities, ctx.vars, ctx.run_dir
```
Rules:
- `requires`/`provides` let the runner reject impossible stories before running
  ("can't attach a forged part before the BMC is up").
- A block may emit only **orchestrator** events itself ("I cut lane A"). Everything
  that happens inside the system must come from a probe.
- Text for people (`title_plain`, `summary_plain`, `analogy`, per-hop
  explanations) lives in the manifest and README, so the UI never invents words.
- New block = no UI code. The console renders any block from its manifest and
  trace. Custom visuals are optional extras.

Block kinds, with examples to build over the phases:
- device: `signal/accelerator` (vendor amd|nvidia), `trust/attach-device`
  (identity genuine|stolen-cert|tampered-fw|unknown|pqc), `facility/cdu`
- fault: `fault/cut-lane`, `fault/corrupt-image`, `facility/leak`
  (location tray|manifold|drip_pan), `fault/kill-bmc`, `fault/ledger-tamper`
- stimulus: `signal/cper-replay`, `lifecycle/stage-update`, `facility/power-surge`
- check: `signal/cper-in-redfish`, `trust/attestation-verdict`,
  `core/coordinator-decision`, `core/ledger-verify`
- system: `system/bmc-boot`, `system/bmc-reboot`, `lifecycle/activate`
- observe: `observe/sensor-read`, `observe/redfish-get`
- story control: `pause` (presenter break with a talking point), `wait_until`, `parallel`

## 3. Story format
`stories/<name>.yaml`:
```yaml
story: bad-night-in-the-rack
title: "A bad night in the rack"
audience_note: "Shows failover, forged-part rejection and a leak during an update."
vars:
  primary_lane: serial
  leak_location: tray
steps:
  - use: system/bmc-boot
  - use: signal/accelerator
    with: {vendor: amd}
  - use: signal/cper-replay
    with: {record: hbm_uncorrectable}
    expect: [{check: signal/cper-in-redfish, within_s: 5}]
  - pause: "The error reached Redfish. Now we break the cable."
  - use: fault/cut-lane
    with: {lane: "${primary_lane}"}
  - use: signal/cper-replay
    expect: [{check: signal/cper-in-redfish, within_s: 10}]
  - use: trust/attach-device
    with: {identity: stolen-cert}
    expect: [{check: trust/attestation-verdict, equals: rejected}]
  - use: lifecycle/stage-update
  - use: facility/leak
    with: {location: "${leak_location}"}
    expect: [{check: core/coordinator-decision, equals: defer_activation}]
```
CLI:
- `sentinel validate stories/x.yaml` — schema, capabilities and params check, no bench needed
- `sentinel run stories/x.yaml --set leak_location=drip_pan [--step] [--speed 0.5]`
- `sentinel replay runs/<run_id>` · `sentinel blocks [--plane trust]` · `sentinel bundle export <run_id>`
- `--step` waits for Enter (terminal) or Next (web) between steps, for presenting.

Every scenario test E01–E27 is a story file; pytest runs them, so tests and demos
can never drift apart.

## 4. Trace event schema (`sentinel.trace/v1`)
One JSON object per line in `trace.jsonl`. JSON Schema lives in
`orchestrator/schemas/trace-v1.json` and is checked in CI and by `sentinel validate-run`.
It is a superset of the console's data contract.

Required:
`schema, scenario_id, run_id, seq, t_ms, ts (ISO 8601), plane, block_id, from, to,
kind (send|process|decision|result|error), title_plain, result, status (ok|fail|skipped),
source {probe: wire|dbus|journal|redfish|qmp|emulator|orchestrator, ref}`

Optional:
`detail_eng, component, iface, code (file:function), plain, analogy, bytes_hex,
fields [{name, value, byte_range: [first,last] | null}],
correlation {mctp_tag, pldm_instance, cper_record_id, redfish_event_id, dbus_path, spdm_session},
evidence_id, metrics {latency_ms, ...}, sample (true only in UI fixtures)`

Rules:
- `source.ref` points into the bundle (pcap/bytes file + offset, journal cursor,
  D-Bus message serial, SSE event id). The UI shows it as "where this came from".
- Correlation fields link hops across probes (an MCTP tag on the wire → the PLDM
  instance in pldmd's log → the CPER record id → the Redfish event id).
- `t_ms` never goes backwards within a run. Clocks: use the host clock, and record
  the BMC/host offset at start in `env.json`.

## 5. Probes (all reuse existing tools)
- wire: host-side emulators log every raw byte they send/receive. Decode with our
  decoders; cross-check against `tshark` (Wireshark MCTP/PLDM dissectors) in tests.
- dbus: `busctl monitor --json=short` over SSH (filter by service).
- journal: `journalctl -f -o json` over SSH.
- redfish: EventService SSE subscription + targeted GETs.
- qmp: QEMU QMP events and commands (also used to inject GPIO/sensor changes).
- emulator: structured logs from host-side emulators.
- A normalizer turns raw probe records into trace events using per-node mapping
  rules (`orchestrator/mappings/*.yaml`). Unmapped records still go to the bundle.

## 6. Run bundle (`runs/<run_id>/`)
`story.resolved.yaml, trace.jsonl, wire/, journal.jsonl, dbus.jsonl, redfish-sse.jsonl,
qmp.jsonl, ledger.jsonl, result.json (each expectation: pass/fail + evidence ids),
env.json (git SHAs, image hash, QEMU/kernel versions, host specs, clock offset),
summary.md (plain-English recap generated from the trace)`.
`runs/` is gitignored. Curated bundles for the demo are copied to `evidence/`.

## 7. Terminal UI (Textual)
- Left: story steps with status (pending / running / pass / fail).
- Middle: live event log (plain line + engineering line, colored by plane).
- Right: the current hop's bytes → decoded fields, and the intermediate result.
- Keys: space = pause, n = next step, e = toggle engineering, b = open bundle path.

## 8. Web console
Visual reference: Nurul's design canvas "Sentinel Platform · Glass-Box Demo Console"
(screens: Scenario picker, Journey player, Bug vs fix, Break it, Evidence ledger,
What it took, Impact calculator, Data contract, Presenter mode). Match its layout
and interactions; adapt where live data needs it. Proposed stack (confirm in the
P01 plan): FastAPI + WebSocket backend in the orchestrator; Vite + React + TypeScript
front end; `@xyflow/react` for the node diagram; lucide icons; Playwright for UI tests.
Additions beyond the canvas:
- **Story composer**: drag blocks from a palette (grouped by plane), set params
  from each block's JSON Schema, see `requires/provides` errors live, save as YAML,
  run. Presets for the three flagship stories.
- **Live vs replay badge** on every screen; replay shows the run id and date.
- **Source drawer** on each hop: the raw probe record it came from.
- **Effort panel** data comes from block READMEs and phase LOG.md entries (what
  failed before it worked), so the "what it took" story is real.
Served from the cloud host; Nurul opens it through an SSH tunnel.

## 9. Honesty rules the code enforces
- Live mode refuses events without a `source.probe`.
- Fixtures with `sample: true` display a SAMPLE watermark; live data never has it.
- Each block shows its manifest `status`; planned blocks can't be run.
- Every screen carries "emulated, not real hardware".
