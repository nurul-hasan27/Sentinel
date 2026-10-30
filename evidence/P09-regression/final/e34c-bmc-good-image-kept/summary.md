# Run 20261030T033109-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [143 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [179 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [68540 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69141 ms] **The BMC answers again from image A** (orchestrator): 69.0 s from power-on
- [69143 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [69144 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [69615 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [69616 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
