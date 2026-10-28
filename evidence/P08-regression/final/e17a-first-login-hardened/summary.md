# Run 20261027T224013-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [150 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [151 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66699 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66700 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [66703 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [69988 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [70029 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70234 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [70234 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [71012 ms] **A new password was set for root** (redfish): HTTP 204
- [71668 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [71868 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T22:41:19+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [72884 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
