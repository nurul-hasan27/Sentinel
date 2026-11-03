# Run 20261101T061619-e16b-ipmi-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [126 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [126 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66986 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66988 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [67539 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [67921 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67968 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [67968 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [68711 ms] **A new password was set for root** (redfish): HTTP 204
- [69554 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [69749 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T06:17:23+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [70965 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [70974 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [71487 ms] **No IPMI daemon with the known weak default in this image** (orchestrator): not present
- [74088 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [74089 ms] **IPMI over the network is closed (UDP 623 not listening)** (orchestrator): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [74089 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
