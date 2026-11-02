# Run 20261101T230641-e40b-metrics-vs-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [165 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [165 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [86295 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [89414 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T23:08:04+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [101999 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [102006 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [102046 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [102046 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [102048 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 3 started
- [102056 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [102056 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [102056 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [102059 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 5 started
- [102190 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [108942 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T23:08:28+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [125682 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 5.37 s** (orchestrator): ledger: facility_received > verdict > actuation
- [125685 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [125685 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [125692 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 7 started
- [128948 ms] **The metrics page was read and parsed: 21 families, 30 numbers** (orchestrator): bind loopback; open holds 0; ledger 9 lines
- [128949 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [128951 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 8 started
- [131014 ms] **Energy: the monitoring page says 28,970 J, the model counted 28,789 to 29,004 J during the read** (orchestrator): page energy read against the model's counter
- [131015 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [131015 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
