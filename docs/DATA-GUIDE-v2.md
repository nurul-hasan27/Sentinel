# Data guide v2 — what the new interface can read
Plain English: every run is saved as an organised record, and a catalog describes everything else. All files are plain JSON or Markdown, so a design can load them with `fetch()` and no server. Everything is "emulated, not real hardware" (the `label` field says so).
A real sample is in `docs/samples/record-e20b/` (an A1 control run of story E20b on image s19, 2026-11-02). The final p10 runs appear under `evidence/P10/` as they finish.

## Folder layout
```
evidence/P10/
  images/<image>/manifest.json         what each final image is (sha256, git sha, packages)
  runs/<story>/<image>/attempt-<n>/    one run
      record.json                      the organised record (below)  <- start here
      logs/summary.plain.md            the run in plain words
      logs/summary.engineering.md      the run for engineers (block internals, assertions, outputs)
      logs/journal-by-unit/<unit>.log  the BMC journal split per service
      trace.jsonl result.json env.json ledger.jsonl journal.jsonl terminal.cast *.pcap …   raw files (evidence)
  index/stories.json blocks.json features.json nodes.json images.json runs.json evidence-map.json
  QUEUE.json                           rerun status: attempts, flaky or not
orchestrator/schemas/run-record.v1.schema.json   the formal shape
```

## record.json (schema `sentinel.record/v1`)
| Field | Meaning |
|---|---|
| `run` | id, story, title, `audience_note` (the story intro), `ok`, `failed_step`, `duration_s`, `attempt`, `image{name,sha256}`, `git{sha,dirty}`, start/end time |
| `story` | the story file, its sha256, variables and the flat list of steps (`kind`: block, pause, parallel) |
| `steps[]` | per step: `block_id`, `plane`, **`title_plain`, `summary_plain`, `analogy`** (plain view), **`summary_eng`** (engineering view), `ok`, `assertions[]`, `outputs{}` (the numbers), `nodes[]` (diagram nodes touched), `probes[]`, `features[]`, `t_start_ms/t_end_ms`, `event_seqs[]`; a pause has `pause_text` |
| `events[]` | the trace, one row per observed event: `seq`, `t_ms`, `step`, `plane`, `kind` (send/result/process/decision), `status`, `from`, `to`, **`title_plain`, `plain`**, **`detail_eng`**, `result`, `source{probe,ref}` (where the fact came from), optional `metrics`/`fields`; bytes stay in the raw files (`has_bytes`) |
| `flow` | `nodes[]` (id, label, plane, where bmc/host/external, icon) and `edges[]` (from, to, count, steps[]) for drawing the path |
| `metrics[]` | every numeric block output with its step |
| `files` | raw files and logs that belong to the run |
Every statement comes from a probe (`source.probe`); none is typed in. Sample data in a UI fixture must carry `"sample": true`.

## Catalog (`index/`)
- **stories.json**: id, file, title, audience note, vars, blocks used, planes, features, `has_hardened_form`, `evidence_status` (`rerun-p10` or `carried`), `reason`, `p10_runs[]`, `p10_ok`, `older_evidence` (newest older bundle).
- **blocks.json**: id, plane, kind, `status` (built / prototype / planned), features, plain and engineering text, params, requires/provides, nodes, probes, `used_by[]`, README path.
- **features.json**: feature id → blocks and stories. **nodes.json**: diagram nodes. **images.json**: the final images. **runs.json**: one row per run. **evidence-map.json**: story → run ids (p10) or older run id.

## Honest labels the UI must keep
Every block and result shows built / prototype / planned, and "emulated, not real hardware". Stories marked `carried` ran on an older image: say so.

## Live data (later in P10)
The same `record.json` shape is produced for live runs; the live page adds a `transport` list (request sent, accepted, first event, last event, dropped) for the browser-to-cloud diagram.
