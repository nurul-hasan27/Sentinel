# Run 20261029T202154-e26-surge-capping — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [124 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67577 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68177 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68179 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 2 started
- [68207 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [68207 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [68207 ms] **Presenter pause** (orchestrator): The rack draws 600 W of its 1000 W budget. Now the workload surges.
- [68209 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 4 started
- [68357 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [68597 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-29T20:23:03+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [68656 ms] **The log entry now exists** (dbus): entry 2
- [69212 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [69243 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [69290 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69330 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [69350 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69385 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [71081 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-29T20:23:05+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [138427 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 2.09 s** (orchestrator): ledger: facility_received > verdict > actuation
- [155865 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-29T20:24:28+00:00", "Message": "The health of resource 'Sentinel facility response power-normal (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-normal (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [156462 ms] **The load is normal again: the BMC removed the cap after 18.0 s** (orchestrator): cap removed
- [156466 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
