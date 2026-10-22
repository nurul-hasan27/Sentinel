# Run 20261021T160304-e16-ipmi-default-key — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [134 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [135 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45409 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [59881 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [59882 ms] **Presenter pause** (orchestrator): The default image: is the IPMI service there, and is it listening?
- [59891 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [60478 ms] **The IPMI daemon in this image contains the known weak default** (orchestrator): /usr/bin/netipmid (fingerprint 87711c44d0958353)
- [61538 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [61539 ms] **IPMI over the network is OPEN (UDP 623)** (orchestrator): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [68613 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-21T16:04:07+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [68708 ms] **The log entry now exists** (dbus): entry 2
- [69438 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [69450 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [69518 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69549 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [69594 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69616 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [90501 ms] **The IPMI-over-network service was stopped and disabled** (ssh): inactive
- [92760 ms] **Door closed after stopping the service** (orchestrator): UDP 623 listening: False
- [92760 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
