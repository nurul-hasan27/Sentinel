# Run 20261027T203533-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70634 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71810 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [71826 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [73611 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T20:36:46+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [161036 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [172965 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [269383 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [279458 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [377296 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [389345 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [389809 ms] **BMC reboot x3: web interface unreachable 99.3 s (median)** (orchestrator): redfish [94.4, 99.3, 102.9], ssh [95.3, 97.9, 101.3]
- [389810 ms] **Measure how long something is out of service** (orchestrator): passed
- [389816 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [445979 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [454983 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [501753 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [510504 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [562397 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [571141 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [571835 ms] **BMC soft-reboot x3: web interface unreachable 54.1 s (median)** (orchestrator): redfish [62.4, 52.2, 54.1], ssh [52.4, 42.7, 53.0]
- [571836 ms] **Measure how long something is out of service** (orchestrator): passed
