# Run 20261028T014347-e34-bmc-recover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [163 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-ecover.static.mtd
- [306627 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [375176 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [376558 ms] **The BMC answers again from image B** (orchestrator): 376.4 s from power-on
- [376570 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [376574 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [381747 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [381747 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [382025 ms] **The log entry now exists** (dbus): entry 2
- [382026 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T01:50:08+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
