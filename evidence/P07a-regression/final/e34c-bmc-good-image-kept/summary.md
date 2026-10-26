# Run 20261026T014208-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [115 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [152 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [49480 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71498 ms] **The BMC answers again from image A** (orchestrator): 71.3 s from power-on
- [71500 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [71501 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [71954 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [71954 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
