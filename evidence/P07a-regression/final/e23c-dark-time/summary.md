# Run 20261025T182413-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [118 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51520 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54905 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54923 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [155560 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [174175 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [179896 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T18:27:11+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [258837 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [267579 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [349054 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [350482 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [355058 ms] **BMC reboot x3: web interface unreachable 78.7 s (median)** (orchestrator): redfish [96.5, 78.7, 75.6], ssh [112.8, 87.8, 72.9]
- [355059 ms] **Measure how long something is out of service** (orchestrator): passed
- [355064 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [413010 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [413610 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [467169 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [473600 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [522806 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [523687 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [526103 ms] **BMC soft-reboot x3: web interface unreachable 50.3 s (median)** (orchestrator): redfish [52.2, 50.3, 46.5], ssh [54.9, 55.9, 44.7]
- [526103 ms] **Measure how long something is out of service** (orchestrator): passed
