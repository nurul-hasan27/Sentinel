# Run 20261101T034818-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [155 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [155 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66991 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67778 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [67780 ms] **Restart the BMC** (orchestrator): step 2 started
- [67780 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [126640 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [127331 ms] **Restart the BMC** (orchestrator): passed
- [127335 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [127761 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [127761 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [127763 ms] **Restart the BMC** (orchestrator): step 4 started
- [127763 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [129648 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T03:50:27+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [218385 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [227478 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [228127 ms] **Restart the BMC** (orchestrator): passed
- [228131 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [228432 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [228432 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
