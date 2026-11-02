# Run 20261101T230855-e40b-metrics-vs-redfish-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [152 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [152 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [72673 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [72676 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [73330 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [73584 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [73608 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [73608 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [74224 ms] **A new password was set for root** (redfish): HTTP 204
- [75082 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [75284 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:07:57+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [76656 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [76658 ms] **Attach the pretend cooling unit** (orchestrator): step 3 started
- [76692 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [76692 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [76694 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 4 started
- [76705 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [76706 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [76706 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [76708 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 6 started
- [76860 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [82288 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T23:10:13+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [99596 ms] **The BMC capped the rack at 950 W - peak 1300 W, back under budget after 1.75 s** (orchestrator): ledger: facility_received > verdict > actuation
- [99598 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [99598 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [99601 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 8 started
- [101945 ms] **The metrics page was read and parsed: 21 families, 31 numbers** (orchestrator): bind loopback; open holds 0; ledger 10 lines
- [101946 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [101948 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 9 started
- [104222 ms] **Energy: the monitoring page says 26,314 J, the model counted 26,165 to 26,343 J during the read** (orchestrator): page energy read against the model's counter
- [104222 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [104222 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
