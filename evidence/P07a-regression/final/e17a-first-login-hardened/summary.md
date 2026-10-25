# Run 20261025T205320-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [142 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [142 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49461 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [49461 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [49463 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [50309 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [50325 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [50553 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [50553 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [51601 ms] **A new password was set for root** (redfish): HTTP 204
- [53678 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [65036 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:54:20+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [77440 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
