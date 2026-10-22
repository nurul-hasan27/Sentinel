# Run 20261022T171850-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [131 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [160 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306615 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [357038 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [362811 ms] **The BMC answers again from image B** (orchestrator): 362.7 s from power-on
- [362816 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [362820 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [363534 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [363535 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
