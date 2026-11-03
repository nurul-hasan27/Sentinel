# Run 20261101T043040-e40b-metrics-vs-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [126 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [126 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67528 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68019 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68021 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [68050 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [68051 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [68052 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 3 started
- [68061 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [68061 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [68061 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [68064 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 5 started
- [68264 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [73009 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T04:31:52+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73805 ms] **The log entry now exists** (dbus): entry 2
- [73829 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T04:31:53+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [74461 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [74481 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [74511 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [74532 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [74568 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [74589 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [88356 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 4.19 s** (orchestrator): ledger: facility_received > verdict > actuation
- [88357 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [88357 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [88359 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 7 started
- [88806 ms] **The metrics page was read and parsed: 21 families, 31 numbers** (orchestrator): bind loopback; open holds 0; ledger 10 lines
- [88806 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [88809 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 8 started
- [94202 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [94202 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
