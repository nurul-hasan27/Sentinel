# Run 20261026T023333-e16b-ipmi-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [128 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [129 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50008 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [50012 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [50507 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [51155 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [51189 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [51189 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [54976 ms] **A new password was set for root** (redfish): HTTP 204
- [55999 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [57872 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [57879 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [58332 ms] **No IPMI daemon with the known weak default in this image** (orchestrator): not present
- [64015 ms] **The log entry now exists** (dbus): entry 2
- [64066 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-26T02:34:36+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [64259 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [64259 ms] **IPMI over the network is closed (UDP 623 not listening)** (orchestrator): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [64259 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
