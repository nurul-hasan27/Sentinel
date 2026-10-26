# Run 20261025T225950-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [150 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [44903 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [52759 ms] **The BMC answers again from image A** (orchestrator): 52.6 s from power-on
- [52761 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [52762 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [53539 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [53539 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
