# Run 20261101T061044-e15b-route-sweep-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [156 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [156 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [64924 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64926 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [66462 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [66523 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66693 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [66694 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [67356 ms] **A new password was set for root** (redfish): HTTP 204
- [69759 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [71554 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T06:11:49+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73881 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [73889 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): step 3 started
- [74020 ms] **Read the web server's own list of who may open which page** (orchestrator): 323 routes, 322 route/method pairs, 1544 privilege symbols
- [329948 ms] **Tried the pages as Anonymous** (redfish): 308 refused as expected, 4 allowed as expected, 0 surprises
- [329948 ms] **Tried the pages as ReadOnly** (redfish): 62 refused as expected, 209 allowed as expected, 1 surprises
- [329949 ms] **Tried the pages as Operator** (redfish): 44 refused as expected, 209 allowed as expected, 1 surprises
- [329949 ms] **Tried the pages as Administrator** (redfish): 0 refused as expected, 224 allowed as expected, 0 surprises
- [329949 ms] **Explained difference: ReadOnly GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [329949 ms] **Explained difference: Operator GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [329949 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): passed
