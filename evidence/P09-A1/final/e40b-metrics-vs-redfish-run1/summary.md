# Run 20261101T042725-e40b-metrics-vs-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [126 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [127 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [69630 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70445 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [70447 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [70483 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [70483 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [70484 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 3 started
- [70491 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [70491 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [70491 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [70494 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 5 started
- [70718 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [71783 ms] **The log entry now exists** (dbus): entry 2
- [71800 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T04:28:36+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [72426 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [72430 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [72510 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [72538 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [72550 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [72567 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [73089 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T04:28:37+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [91314 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 1.83 s** (orchestrator): ledger: facility_received > verdict > actuation
- [91316 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [91316 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [91318 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 7 started
- [92167 ms] **The metrics page was read and parsed: 21 families, 31 numbers** (orchestrator): bind loopback; open holds 0; ledger 10 lines
- [92168 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [92170 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 8 started
- [93741 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [93742 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
