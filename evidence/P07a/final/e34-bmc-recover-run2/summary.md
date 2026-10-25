# Run 20261025T173745-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [148 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306595 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [355068 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [359282 ms] **The BMC answers again from image B** (orchestrator): 359.1 s from power-on
- [359285 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [359286 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [360162 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [360162 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
