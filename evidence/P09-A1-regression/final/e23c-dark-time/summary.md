# Run 20261101T010954-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [133 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67200 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69446 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T01:10:58+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [99503 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [99576 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [178720 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [191552 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [283949 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [295625 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [386893 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [399086 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [399811 ms] **BMC reboot x3: web interface unreachable 96.8 s (median)** (orchestrator): redfish [86.0, 97.5, 96.8], ssh [84.3, 94.9, 94.3]
- [399811 ms] **Measure how long something is out of service** (orchestrator): passed
- [399850 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [457116 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [464964 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [520372 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [527619 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [597325 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [602465 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [603337 ms] **BMC soft-reboot x3: web interface unreachable 59.2 s (median)** (orchestrator): redfish [59.2, 58.4, 67.0], ssh [50.4, 50.2, 65.3]
- [603339 ms] **Measure how long something is out of service** (orchestrator): passed
