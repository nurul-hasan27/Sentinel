# Run 20261101T015833-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [158 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [72198 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72862 ms] **The BMC answers again from image A** (orchestrator): 72.7 s from power-on
- [72864 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [72865 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [73214 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [73214 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [73564 ms] **The log entry now exists** (dbus): entry 2
- [73566 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T01:59:46+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
