# Run 20261027T171229-e26-surge-capping — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [139 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [140 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [61941 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [63566 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [63568 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 2 started
- [63598 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [63598 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [63598 ms] **Presenter pause** (orchestrator): The rack draws 600 W of its 1000 W budget. Now the workload surges.
- [63601 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 4 started
- [63736 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s (the limiter will ignore a cap)
- [64551 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T17:13:32+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [64554 ms] **The log entry now exists** (dbus): entry 2
- [65249 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-27T17:13:33+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [65413 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [65446 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [65512 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [65521 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [65568 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [65582 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [133792 ms] **The BMC did not manage to cap the rack - peak 1300 W, back under budget after None s** (orchestrator): ledger: facility_received > verdict > actuation > escalation
- [133797 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
