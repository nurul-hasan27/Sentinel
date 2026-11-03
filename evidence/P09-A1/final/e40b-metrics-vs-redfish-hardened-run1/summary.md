# Run 20261101T060638-e40b-metrics-vs-redfish-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [140 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [140 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66248 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66250 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [66846 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [67130 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67164 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [67164 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [68025 ms] **A new password was set for root** (redfish): HTTP 204
- [68781 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [68911 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T06:07:41+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [70079 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [70081 ms] **Attach the pretend cooling unit** (orchestrator): step 3 started
- [70109 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [70109 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [70110 ms] **Attach a pretend rack power meter and limiter** (orchestrator): step 4 started
- [70120 ms] **Pretend rack power attached (model)** (orchestrator): budget 1000 W, drawing 600 W, no cap
- [70120 ms] **Attach a pretend rack power meter and limiter** (orchestrator): passed
- [70120 ms] **Presenter pause** (orchestrator): A power surge, capped by the BMC at 95 % of the budget.
- [70122 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): step 6 started
- [70257 ms] **Surge: the rack suddenly wants 130 % of its power budget** (orchestrator): over 2 s
- [72019 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-11-01T06:07:49+00:00", "Message": "The health of resource 'Sentinel facility response power-over-budget (rack power)' has changed to OK.", "MessageArgs": [ "Sentinel facility response power-over-budget (rack power)", "OK" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedOK", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [90880 ms] **The BMC capped the rack at 950 W - peak 1194 W, back under budget after 0.92 s** (orchestrator): ledger: facility_received > verdict > actuation
- [90881 ms] **A power surge hits the rack: does the BMC cap it back under budget?** (orchestrator): passed
- [90881 ms] **Presenter pause** (orchestrator): The monitoring page is read, then Redfish is asked for the same thing.
- [90883 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): step 8 started
- [91908 ms] **The metrics page was read and parsed: 21 families, 31 numbers** (orchestrator): bind loopback; open holds 0; ledger 10 lines
- [91908 ms] **Read the BMC's page of numbers the way a monitoring tool does, and check it** (orchestrator): passed
- [91910 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): step 9 started
- [93893 ms] **Redfish says 950 W, the monitoring page says 950 W** (orchestrator): difference 0.0 W (allowed 47.5 W); limit 950
- [93894 ms] **Do the monitoring page and the BMC's Redfish interface tell the same power story?** (orchestrator): passed
