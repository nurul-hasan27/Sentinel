---
name: new-block
description: Create a new plug-and-play demo block with manifest, implementation, README and tests, following docs/DEMO_SYSTEM.md.
argument-hint: "[plane/name]"
---
Create block $ARGUMENTS.

1. Check the block is listed in the approved PLAN.md. If not, stop and ask.
2. Create `blocks/$ARGUMENTS/` with `block.yaml` (all manifest fields from
   DEMO_SYSTEM §2, params as JSON Schema with defaults), `block.py` (SDK
   lifecycle: setup, run, verify, teardown), `README.md` from
   `docs/templates/BLOCK.md`, and `tests/`.
3. Add any new diagram nodes to `docs/nodes.yaml` and probe mappings to
   `orchestrator/mappings/`.
4. The block may emit only orchestrator events itself. Everything else must come
   from probes. Plain-language text goes in the manifest and README.
5. Write a minimal story using the block and run `sentinel validate` on it, then
   run it on the bench. Check the trace validates and every hop has a source.
6. Confirm the block appears in `sentinel blocks` and in the console palette.
