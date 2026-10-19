# ADR 0004 · sentinel.trace/v1 is our own schema, mapped to standards
Date: 2026-10-20 · Phase: P01 · Status: accepted

## Context
The console must show, per hop, plain words, engineering detail, decoded bytes and where the data came from.
## Options considered
1. CloudEvents — good envelope, no place for per-hop plain/engineering text or byte ranges.
2. OpenTelemetry logs — great transport, heavy; file exporter spec still "Development".
3. Own JSON Schema, with a documented mapping to both (chosen).
## Decision
`orchestrator/schemas/trace-v1.json`, one JSON object per line. Mapping: id = run_id+seq, source = source.probe, type = kind, time = ts (CloudEvents); Timestamp/Body/Attributes (OTel). Terminal recordings use asciinema v3 in the bundle.
## Consequences
Exporters can be added later; raw probe records are always kept beside the trace. Validation: `sentinel.trace.validate_event/validate_run` (live runs reject sample events and missing probe sources).
## Evidence and links
orchestrator/tests/test_trace.py; scout report 2026-10-20 in docs/phases/P01-demo-spine/PLAN.md §3
