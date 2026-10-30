# Run 20261030T020307-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [137 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [137 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68090 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68700 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68702 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [68968 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [69859 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [69859 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [69859 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [70161 ms] **The log entry now exists** (dbus): entry 2
- [70162 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T02:04:17+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
