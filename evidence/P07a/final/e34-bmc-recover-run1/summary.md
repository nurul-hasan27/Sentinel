# Run 20261025T110651-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [118 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [146 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306592 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [375605 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [399079 ms] **The BMC answers again from image B** (orchestrator): 398.9 s from power-on
- [399094 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [399098 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [399434 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [399435 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
