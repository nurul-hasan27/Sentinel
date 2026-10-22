# Run 20261022T020737-e17-posture-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [131 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [132 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56089 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56092 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [57481 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [58285 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [58342 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [58342 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [63320 ms] **A new password was set for root** (redfish): HTTP 204
- [66109 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [70639 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T02:08:42+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [122171 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [122175 ms] **Which network doors does the BMC leave open?** (orchestrator): step 3 started
- [146390 ms] **4 network doors are open from outside; 1 are not on the documented list** (orchestrator): listening: 22/tcp, 443/tcp, 2200/tcp, 5353/udp; not documented: 5353/udp
- [146390 ms] **Which network doors does the BMC leave open?** (orchestrator): passed
- [146400 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): step 4 started
- [149300 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [149775 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService
- [150539 ms] **PASS (15): IPMI over the network is off (service not listening)** (ssh): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [150539 ms] **PASS (15): the factory password must be changed at first login** (ssh): root PasswordChangeRequired: True
- [150540 ms] **PASS (15): firmware packages are signature-checked (a signing key is installed in the image)** (ssh): image signing key installed: True
- [150540 ms] **PASS (10): the image does not trust the publicly known upstream signing key** (ssh): signing key installed: True; it is the public upstream key: False
- [150540 ms] **FAIL (10): no open network door beyond the documented list** (ssh): open but not documented: ['5353/udp']
- [150541 ms] **PASS (10): five sample management pages refuse a stranger (HTTP 401)** (ssh): stranger got: {'/redfish/v1/Systems': 401, '/redfish/v1/Managers': 401, '/redfish/v1/Chassis': 401, '/redfish/v1/AccountService': 401, '/redfish/v1/UpdateService': 401}
- [150541 ms] **PASS (10): no SSH host key or private key is stored in the image** (ssh): keys stored in the image: False
- [150541 ms] **FAIL (5): repeated wrong passwords lock an account (threshold above 0)** (ssh): AccountLockoutThreshold: 0
- [150541 ms] **PASS (5): passwords must be at least 8 characters** (ssh): MinPasswordLength: 8
- [150542 ms] **PASS (5): no plain-HTTP management port (80) is open** (ssh): TCP 80 listening: False
- [150542 ms] **Posture score 85 / 100** (orchestrator): 8 of 10 questions pass
- [150543 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): passed
