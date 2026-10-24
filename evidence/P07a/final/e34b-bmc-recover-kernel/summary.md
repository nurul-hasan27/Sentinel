# Run 20261022T222841-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [192 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [257 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306879 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.6 s
- [361777 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [379576 ms] **The BMC answers again from image B** (orchestrator): 379.3 s from power-on
- [379621 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [379625 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [380112 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [380113 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
