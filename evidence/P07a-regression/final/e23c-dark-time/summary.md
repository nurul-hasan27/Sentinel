# Run 20261025T120025-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [48553 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72114 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T12:01:31+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75935 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [75966 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [164324 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [165311 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [256776 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [266061 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [359774 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [370923 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [371649 ms] **BMC reboot x3: web interface unreachable 80.9 s (median)** (orchestrator): redfish [80.9, 80.6, 88.1], ssh [82.9, 90.5, 97.2]
- [371650 ms] **Measure how long something is out of service** (orchestrator): passed
- [371656 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [430653 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [440880 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [498555 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [507369 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [560200 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [571843 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [572567 ms] **BMC soft-reboot x3: web interface unreachable 50.1 s (median)** (orchestrator): redfish [53.3, 48.0, 50.1], ssh [63.1, 60.0, 58.1]
- [572567 ms] **Measure how long something is out of service** (orchestrator): passed
