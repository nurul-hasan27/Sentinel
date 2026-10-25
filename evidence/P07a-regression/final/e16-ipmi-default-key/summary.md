# Run 20261025T121543-e16-ipmi-default-key — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57030 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [59832 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [59832 ms] **Presenter pause** (orchestrator): The default image: is the IPMI service there, and is it listening?
- [59841 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [60373 ms] **The IPMI daemon in this image contains the known weak default** (orchestrator): /usr/bin/netipmid (fingerprint 87711c44d0958353)
- [68327 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [68327 ms] **IPMI over the network is OPEN (UDP 623)** (orchestrator): UDP 623 listening: True; Redfish IPMI.ProtocolEnabled: True
- [70390 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [74466 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T12:16:55+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [74482 ms] **The log entry now exists** (dbus): entry 2
- [75314 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [75338 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [75388 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75420 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [75476 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75495 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [112063 ms] **The IPMI-over-network service was stopped and disabled** (ssh): inactive
- [114543 ms] **Door closed after stopping the service** (orchestrator): UDP 623 listening: False
- [114544 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
