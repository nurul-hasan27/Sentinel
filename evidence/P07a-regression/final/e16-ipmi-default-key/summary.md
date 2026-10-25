# Run 20261025T021618-e16-ipmi-default-key — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [125 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [125 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68242 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [87236 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:08:08+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [88098 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [88099 ms] **Presenter pause** (orchestrator): The default image: is the IPMI service there, and is it listening?
- [88112 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [88542 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [88578 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [88872 ms] **The IPMI daemon in this image contains the known weak default** (orchestrator): /usr/bin/netipmid (fingerprint 87711c44d0958353)
- [90022 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [90022 ms] **IPMI over the network is OPEN (UDP 623)** (orchestrator): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [137343 ms] **The IPMI-over-network service was stopped and disabled** (ssh): inactive
- [139780 ms] **Door closed after stopping the service** (orchestrator): UDP 623 listening: False
- [139782 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
