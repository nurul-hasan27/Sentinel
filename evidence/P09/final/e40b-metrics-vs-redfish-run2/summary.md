# Run 20261029T185958-e40b-metrics-vs-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [142 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [142 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67842 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [74383 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-29T19:01:06+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [88038 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [88040 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [88067 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [88067 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [88069 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 3 started
- [88078 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [88078 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [88078 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [88081 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 5 started
- [88184 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [92298 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-29T19:01:29+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [108253 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 3.01 s** (orchestrator): ledger: facility_received > verdict > actuation
- [108254 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [108254 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [108256 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 7 started
- [108780 ms] **The metrics page was read and parsed: 21 families, 30 numbers** (orchestrator): bind loopback; open holds 0; ledger 9 lines
- [108781 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [108783 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 8 started
- [110181 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [110181 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
