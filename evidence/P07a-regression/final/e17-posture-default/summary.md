# Run 20261025T040600-e17-posture-default — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [115 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [116 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47409 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61736 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61739 ms] **Which network doors does the BMC leave open?** (orchestrator): step 2 started
- [67874 ms] **The log entry now exists** (dbus): entry 2
- [67889 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T04:07:07+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [68466 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [68493 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [68550 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [68568 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [68584 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [68601 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [136692 ms] **6 network doors are open from outside; 2 are not on the documented list** (orchestrator): listening: 22/tcp, 443/tcp, 2200/tcp, 623/udp, 5353/udp, 51835/udp; not documented: 5353/udp, 51835/udp
- [136694 ms] **Which network doors does the BMC leave open?** (orchestrator): found ['51835/udp', '5353/udp'], expected ['5353/udp']
