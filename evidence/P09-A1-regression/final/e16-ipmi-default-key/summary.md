# Run 20261031T211158-e16-ipmi-default-key — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [205 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [206 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [90137 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [91255 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [91256 ms] **Presenter pause** (orchestrator): The default image: is the IPMI service there, and is it listening?
- [91266 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [92139 ms] **The IPMI daemon in this image contains the known weak default** (orchestrator): /usr/bin/netipmid (fingerprint 87711c44d0958353)
- [93652 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [93652 ms] **IPMI over the network is OPEN (UDP 623)** (orchestrator): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [93945 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-31T21:13:32+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [94011 ms] **The log entry now exists** (dbus): entry 2
- [94710 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [94713 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [94784 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [94825 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [94863 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [94887 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [148094 ms] **The IPMI-over-network service was stopped and disabled** (ssh): inactive
- [150527 ms] **Door closed after stopping the service** (orchestrator): UDP 623 listening: False
- [150528 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
