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
