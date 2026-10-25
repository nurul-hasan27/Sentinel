# Run 20261025T175019-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [150 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306621 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [350855 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [369484 ms] **The BMC answers again from image B** (orchestrator): 369.3 s from power-on
- [369493 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [369496 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [369803 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [369803 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
