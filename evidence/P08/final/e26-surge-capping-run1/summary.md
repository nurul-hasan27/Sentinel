# Run 20261027T170125-e26-surge-capping — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [187 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [187 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [112066 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [113976 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:08:26+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [141231 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [141233 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 2 started
- [141269 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [141269 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [141269 ms] **Presenter pause** (orchestrator): The rack draws 600 W of its 1000 W budget. Now the workload surges.
- [141272 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 4 started
- [141473 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [150800 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-27T17:03:54+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [211610 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 4.75 s** (orchestrator): ledger: facility_received > verdict > actuation
- [236635 ms] **The load is normal again: the BMC removed the cap after 25.0 s** (orchestrator): cap removed
- [236655 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [238244 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-27T17:05:05+00:00", "Message": "The health of resource 'Sentinel facility response power-normal (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-normal (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
