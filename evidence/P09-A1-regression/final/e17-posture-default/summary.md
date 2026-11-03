# Run 20261031T211434-e17-posture-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [152 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [153 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [97884 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [100127 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-31T21:16:14+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [113355 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [113360 ms] **Which network doors does the BMC leave open?** (orchestrator): step 2 started
- [196255 ms] **5 network doors are open from outside; 1 are not on the documented list** (orchestrator): listening: 22/tcp, 443/tcp, 2200/tcp, 623/udp, 5353/udp; not documented: 5353/udp
- [196257 ms] **Which network doors does the BMC leave open?** (orchestrator): passed
- [196257 ms] **Presenter pause** (orchestrator): Now the ten questions, each with its evidence.
- [196276 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): step 4 started
- [198957 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [199245 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService
- [199920 ms] **FAIL (15): IPMI over the network is off (service not listening)** (ssh): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [199920 ms] **FAIL (15): the factory password must be changed at first login** (ssh): root PasswordChangeRequired: False
- [199920 ms] **FAIL (15): firmware packages are signature-checked (a signing key is installed in the image)** (ssh): image signing key installed: False
- [199920 ms] **FAIL (10): the image does not trust the publicly known upstream signing key** (ssh): signing key installed: False; it is the public upstream key: False
- [199920 ms] **FAIL (10): no open network door beyond the documented list** (ssh): open but not documented: ['5353/udp']
- [199921 ms] **PASS (10): five sample management pages refuse a stranger (HTTP 401)** (ssh): stranger got: {'/redfish/v1/Systems': 401, '/redfish/v1/Managers': 401, '/redfish/v1/Chassis': 401, '/redfish/v1/AccountService': 401, '/redfish/v1/UpdateService': 401}
- [199921 ms] **PASS (10): no SSH host key or private key is stored in the image** (ssh): keys stored in the image: False
- [199921 ms] **FAIL (5): repeated wrong passwords lock an account (threshold above 0)** (ssh): AccountLockoutThreshold: 0
- [199921 ms] **PASS (5): passwords must be at least 8 characters** (ssh): MinPasswordLength: 8
- [199921 ms] **PASS (5): no plain-HTTP management port (80) is open** (ssh): TCP 80 listening: False
- [199921 ms] **Posture score 30 / 100** (orchestrator): 4 of 10 questions pass
- [199921 ms] **How locked-down is this BMC? A score with the reason for every point** (orchestrator): passed
