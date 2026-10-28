# Run 20261028T015642-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [139 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [181 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306636 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [372067 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [372775 ms] **The BMC answers again from image B** (orchestrator): 372.6 s from power-on
- [372795 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [372797 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [373154 ms] **The log entry now exists** (dbus): entry 2
- [373218 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T02:02:55+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [373788 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [373788 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [374078 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [374079 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [374079 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [374079 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [374079 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [374080 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
