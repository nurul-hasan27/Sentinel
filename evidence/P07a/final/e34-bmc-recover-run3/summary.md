# Run 20261025T174350-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [142 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306587 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [358230 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [377711 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T17:50:02+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [383647 ms] **The BMC answers again from image B** (orchestrator): 383.5 s from power-on
- [383650 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [383651 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [384017 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [384018 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
