# Run 20261022T220709-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [178 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [64080 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [85141 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T22:08:33+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [85746 ms] **The BMC answers again from image A** (orchestrator): 85.6 s from power-on
- [85748 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [85752 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [86199 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [86199 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
