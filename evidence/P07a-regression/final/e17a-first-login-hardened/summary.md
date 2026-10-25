# Run 20261025T042252-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [145 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [145 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [52104 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [52105 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [52107 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [53027 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [53382 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [53401 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [53401 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [54110 ms] **A new password was set for root** (redfish): HTTP 204
- [54587 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [64098 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:07:49+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [67164 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
