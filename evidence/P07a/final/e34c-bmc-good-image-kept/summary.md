# Run 20261025T173001-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [144 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [47007 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69345 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T17:31:04+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [74421 ms] **The BMC answers again from image A** (orchestrator): 74.3 s from power-on
- [74422 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [74424 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [74812 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [74812 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
