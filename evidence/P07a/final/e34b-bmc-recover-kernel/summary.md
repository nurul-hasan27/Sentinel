# Run 20261025T112623-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [150 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306569 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [354489 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [378092 ms] **The BMC answers again from image B** (orchestrator): 377.9 s from power-on
- [378103 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [378105 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [378500 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [378500 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
