# Run 20261025T201735-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [151 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [50794 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [60578 ms] **The BMC answers again from image A** (orchestrator): 60.4 s from power-on
- [60580 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [60582 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [62635 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [62635 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
