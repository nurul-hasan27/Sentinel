# Run 20261027T171712-e26-surge-capping — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [137 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [137 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67254 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68222 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68226 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 2 started
- [68288 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [68288 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [68288 ms] **Presenter pause** (orchestrator): The rack draws 600 W of its 1000 W budget. Now the workload surges.
- [68291 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 4 started
- [68529 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s (the limiter will ignore a cap)
- [69980 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T17:18:21+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [69989 ms] **The log entry now exists** (dbus): entry 2
- [70765 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [70765 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [70794 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [70821 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [70846 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [70866 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [74058 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-27T17:18:24+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [138607 ms] **The BMC did not manage to cap the rack - peak 1300 W, back under budget after None s** (orchestrator): ledger: facility_received > verdict > actuation > escalation
- [138618 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
