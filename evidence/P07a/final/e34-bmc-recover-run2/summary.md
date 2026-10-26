# Run 20261025T230720-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [162 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306629 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [357986 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [362920 ms] **The BMC answers again from image B** (orchestrator): 362.8 s from power-on
- [362937 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [362940 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [364051 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [364051 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
