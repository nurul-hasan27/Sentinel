# Run 20261027T210706-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [115 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [115 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [59080 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [59500 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [59502 ms] **Restart the BMC** (orchestrator): step 2 started
- [59503 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [112595 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [113353 ms] **Restart the BMC** (orchestrator): passed
- [113354 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [113696 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [113697 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [113697 ms] **Restart the BMC** (orchestrator): step 4 started
- [113698 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [115330 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T21:09:01+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [212100 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [224752 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [226117 ms] **Restart the BMC** (orchestrator): passed
- [226127 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [227331 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [227331 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
