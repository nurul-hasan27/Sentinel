# Run 20261028T015014-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [140 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [188 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306644 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [374077 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [381044 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T01:56:29+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [382525 ms] **The BMC answers again from image B** (orchestrator): 382.3 s from power-on
- [382554 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [382557 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [382879 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [382879 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
