# Run 20261025T173121-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [160 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [183 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306643 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [362928 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [378184 ms] **The BMC answers again from image B** (orchestrator): 378.0 s from power-on
- [378187 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [378190 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [378709 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [378709 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
