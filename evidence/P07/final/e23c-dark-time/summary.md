# Run 20261022T051500-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [118 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [119 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [61209 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [79911 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [79937 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [80695 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T05:16:21+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [190276 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [213125 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [310486 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [327896 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [438810 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [448088 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [449874 ms] **BMC reboot x3: web interface unreachable 103.0 s (median)** (orchestrator): redfish [106.6, 92.5, 103.0], ssh [126.9, 108.9, 112.6]
- [449874 ms] **Measure how long something is out of service** (orchestrator): passed
- [449887 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [520377 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [528265 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [587349 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [597407 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [672749 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [679952 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [680743 ms] **BMC soft-reboot x3: web interface unreachable 66.8 s (median)** (orchestrator): redfish [72.1, 56.9, 66.8], ssh [74.8, 62.0, 75.8]
- [680744 ms] **Measure how long something is out of service** (orchestrator): passed
