# Run 20261025T210707-e16b-ipmi-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [134 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [135 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49180 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [49183 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [50053 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [50703 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [50703 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [50748 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [51792 ms] **A new password was set for root** (redfish): HTTP 204
- [52168 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [63510 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [63519 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [63978 ms] **No IPMI daemon with the known weak default in this image** (orchestrator): not present
- [64931 ms] **The log entry now exists** (dbus): entry 2
- [64980 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T21:08:12+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [65651 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [65651 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [65676 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [65701 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [65755 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [65780 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [66772 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [66773 ms] **IPMI over the network is closed (UDP 623 not listening)** (orchestrator): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [66773 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
