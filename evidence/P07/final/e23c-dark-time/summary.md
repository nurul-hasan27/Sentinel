# Run 20261022T014410-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [113 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [114 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [52474 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [57241 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [57256 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [157049 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [168766 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [169860 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T01:46:56+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [264645 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [284911 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [392191 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [406618 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [407177 ms] **BMC reboot x3: web interface unreachable 92.4 s (median)** (orchestrator): redfish [92.4, 91.3, 102.7], ssh [105.5, 111.4, 114.5]
- [407178 ms] **Measure how long something is out of service** (orchestrator): passed
- [407186 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [469770 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [479116 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [542257 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [546444 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [616925 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [622998 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [623773 ms] **BMC soft-reboot x3: web interface unreachable 56.9 s (median)** (orchestrator): redfish [56.3, 56.9, 60.1], ssh [65.9, 63.2, 69.6]
- [623773 ms] **Measure how long something is out of service** (orchestrator): passed
