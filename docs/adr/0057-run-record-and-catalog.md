# ADR 0057 · One organised record per run, and a catalog of small JSON files
Date: 2026-11-03 · Phase: P10 · Status: accepted (plan approved; layout is Nurul's request: "save the output log etc in more organised way")

## Context
A run leaves about ten raw files (trace, result, env, ledger, journal, pcap, cast, ssh). The console and the terminal UI each re-read and re-interpret them. Nurul is redesigning both, and wants the plain and the engineering view of every run to be data, not code.

## Decision
- Keep the raw files untouched (evidence). Add, per run folder, `record.json` (schema `sentinel.record/v1`) and `logs/` (journal split per service, a plain summary, an engineering summary). Everything in them is derived from the same folder, the story file and the block manifests; `bench/check-records.py` recomputes and fails on any difference.
- Plain text and engineering text are separate fields (`summary_plain`/`plain` and `summary_eng`/`detail_eng`), so a UI can show either, or both.
- Put the diagram in the data (`flow.nodes`, `flow.edges`, per-step `nodes`), so a UI draws the path without parsing events.
- Catalog in `evidence/P10/index/*.json` (stories, blocks, features, nodes, images, runs, evidence-map). A story not rerun on p10 is listed as `carried`, with its reason; it is never presented as a p10 run.
- Static files first; the server (`/api/v2/...`) only serves the same files, so the replay site on a static host and the live server read identical data.

## Consequences
The record is a copy of facts, so it is large (about 60 KB for a 65-event run) and can go stale if the exporter changes: the checker catches that. The old console keeps working from the raw files until the redesign switches to the records.

## Evidence and links
bench/export-record.py, bench/check-records.py, bench/build-catalog.py, orchestrator/schemas/run-record.v1.schema.json, docs/DATA-GUIDE-v2.md, docs/samples/record-e20b/.
