# Run 20261101T230444-e40b-metrics-vs-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [147 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [147 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [90123 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [90876 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [90879 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [90921 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [90922 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [90923 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 3 started
- [90931 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [90932 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [90932 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [90934 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 5 started
- [91107 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [92781 ms] **The log entry now exists** (dbus): entry 2
- [92841 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T23:06:17+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [93444 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [93479 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [93489 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [93514 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [93540 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [93555 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [96744 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T23:06:21+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [111458 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 5.06 s** (orchestrator): ledger: facility_received > verdict > actuation
- [111461 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [111461 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [111466 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 7 started
- [112249 ms] **The metrics page was read and parsed: 21 families, 31 numbers** (orchestrator): bind loopback; open holds 0; ledger 10 lines
- [112250 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [112253 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 8 started
- [114317 ms] **Energy: the monitoring page says 23,522 J, the model counted 23,344 to 23,541 J during the read** (orchestrator): page energy read against the model's counter
- [114317 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [114317 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
