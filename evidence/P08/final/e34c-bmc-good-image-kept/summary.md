# Run 20261028T013616-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [154 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [214 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [65878 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67037 ms] **The BMC answers again from image A** (orchestrator): 66.8 s from power-on
- [67039 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [67040 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [67925 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [67925 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [68201 ms] **The log entry now exists** (dbus): entry 2
- [68202 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T01:37:24+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
