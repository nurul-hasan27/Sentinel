# Run 20261022T173133-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [152 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306616 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [360988 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [370410 ms] **The BMC answers again from image B** (orchestrator): 370.3 s from power-on
- [370417 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [370420 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [372657 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [372658 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
