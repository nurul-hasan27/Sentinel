# Run 20261022T060108-e15-route-sweep — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [141 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [142 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [59515 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [79914 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T06:02:28+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [90527 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [90528 ms] **Presenter pause** (orchestrator): The BMC is up. Now we compare what its web server promises with what it actually does.
- [90538 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): step 3 started
- [90693 ms] **Read the web server's own list of who may open which page** (orchestrator): 323 routes, 322 route/method pairs, 1544 privilege symbols
- [352147 ms] **Tried the pages as Anonymous** (redfish): 308 refused as expected, 4 allowed as expected, 0 surprises
- [352150 ms] **Tried the pages as ReadOnly** (redfish): 59 refused as expected, 209 allowed as expected, 1 surprises
- [352150 ms] **Tried the pages as Operator** (redfish): 41 refused as expected, 209 allowed as expected, 1 surprises
- [352151 ms] **Tried the pages as Administrator** (redfish): 0 refused as expected, 224 allowed as expected, 0 surprises
- [352151 ms] **Explained difference: ReadOnly GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [352151 ms] **Explained difference: Operator GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [352151 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): passed
