# Run 20261022T171144-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [225 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [247 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [49265 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54333 ms] **The BMC answers again from image A** (orchestrator): 54.1 s from power-on
- [54334 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [54336 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [55532 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [55533 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
