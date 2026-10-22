# Run 20261022T060703-e16-ipmi-default-key — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [120 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [61846 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67798 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [67918 ms] **Presenter pause** (orchestrator): The default image: is the IPMI service there, and is it listening?
- [68092 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [69221 ms] **The IPMI daemon in this image contains the known weak default** (orchestrator): /usr/bin/netipmid (fingerprint 87711c44d0958353)
- [77272 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [77274 ms] **IPMI over the network is OPEN (UDP 623)** (orchestrator): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [86239 ms] **The log entry now exists** (dbus): entry 2
- [86274 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T06:08:28+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [91520 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [91569 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [91668 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [91714 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [91804 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [91805 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [112538 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [129927 ms] **The IPMI-over-network service was stopped and disabled** (ssh): inactive
- [132303 ms] **Door closed after stopping the service** (orchestrator): UDP 623 listening: False
- [132304 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
