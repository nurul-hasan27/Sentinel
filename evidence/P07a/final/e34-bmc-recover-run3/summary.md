# Run 20261022T222210-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [162 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [198 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306937 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.7 s
- [368784 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [379078 ms] **The BMC answers again from image B** (orchestrator): 378.9 s from power-on
- [379221 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [379244 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [384482 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [384483 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
