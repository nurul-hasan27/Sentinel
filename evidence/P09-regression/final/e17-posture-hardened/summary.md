# Run 20261030T053427-e17-posture-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [130 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [131 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [65542 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [65544 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [66149 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [66215 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66432 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [66432 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [67209 ms] **A new password was set for root** (redfish): HTTP 204
- [67921 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [68100 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T05:35:30+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [69041 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [69044 ms] **Which network doors does the BMC leave open?** (orchestrator): step 3 started
- [164518 ms] **4 network doors are open from outside; 1 are not on the documented list** (orchestrator): listening: 22/tcp, 443/tcp, 2200/tcp, 5353/udp; not documented: 5353/udp
- [164519 ms] **Which network doors does the BMC leave open?** (orchestrator): passed
- [164533 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): step 4 started
- [166702 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [167077 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService
- [167674 ms] **PASS (15): IPMI over the network is off (service not listening)** (ssh): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [167674 ms] **PASS (15): the factory password must be changed at first login** (ssh): root PasswordChangeRequired: True
- [167674 ms] **PASS (15): firmware packages are signature-checked (a signing key is installed in the image)** (ssh): image signing key installed: True
- [167674 ms] **PASS (10): the image does not trust the publicly known upstream signing key** (ssh): signing key installed: True; it is the public upstream key: False
- [167674 ms] **FAIL (10): no open network door beyond the documented list** (ssh): open but not documented: ['5353/udp']
- [167674 ms] **PASS (10): five sample management pages refuse a stranger (HTTP 401)** (ssh): stranger got: {'/redfish/v1/Systems': 401, '/redfish/v1/Managers': 401, '/redfish/v1/Chassis': 401, '/redfish/v1/AccountService': 401, '/redfish/v1/UpdateService': 401}
- [167675 ms] **PASS (10): no SSH host key or private key is stored in the image** (ssh): keys stored in the image: False
- [167675 ms] **FAIL (5): repeated wrong passwords lock an account (threshold above 0)** (ssh): AccountLockoutThreshold: 0
- [167675 ms] **PASS (5): passwords must be at least 8 characters** (ssh): MinPasswordLength: 8
- [167675 ms] **PASS (5): no plain-HTTP management port (80) is open** (ssh): TCP 80 listening: False
- [167675 ms] **Posture score 85 / 100** (orchestrator): 8 of 10 questions pass
- [167675 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): passed
