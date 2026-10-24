# Run 20261022T221526-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [144 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [196 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [307372 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 307.2 s
- [382028 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [395394 ms] **The BMC answers again from image B** (orchestrator): 395.2 s from power-on
- [395435 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [395444 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [398487 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [398487 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
