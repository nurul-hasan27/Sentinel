# Run 20261030T024409-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [124 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70814 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71951 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [72007 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [74272 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T02:45:23+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [166388 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [178525 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [266614 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [277684 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [370657 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [386108 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [386628 ms] **BMC reboot x3: web interface unreachable 100.7 s (median)** (orchestrator): redfish [100.7, 92.4, 100.8], ssh [97.2, 90.7, 98.7]
- [386629 ms] **Measure how long something is out of service** (orchestrator): passed
- [386635 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [445787 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [455736 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [510154 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [519337 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [576166 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [583489 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [584899 ms] **BMC soft-reboot x3: web interface unreachable 59.8 s (median)** (orchestrator): redfish [62.3, 59.8, 57.4], ssh [63.2, 57.3, 49.3]
- [584900 ms] **Measure how long something is out of service** (orchestrator): passed
