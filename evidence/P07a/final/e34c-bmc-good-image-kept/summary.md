# Run 20261025T110542-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [160 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [46441 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [63156 ms] **The BMC answers again from image A** (orchestrator): 63.0 s from power-on
- [63158 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [63159 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [63475 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [63475 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
