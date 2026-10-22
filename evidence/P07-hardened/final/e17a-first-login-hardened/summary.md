# Run 20261022T020623-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [112 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [113 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51408 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [51409 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [51411 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [53188 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [53232 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [53629 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [53630 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [57003 ms] **A new password was set for root** (redfish): HTTP 204
- [60285 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [70527 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T02:07:28+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [72430 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
