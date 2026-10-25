# Run 20261025T135558-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [128 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [168 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [48692 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61285 ms] **The BMC answers again from image A** (orchestrator): 61.1 s from power-on
- [61286 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [61289 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [61704 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [61705 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
