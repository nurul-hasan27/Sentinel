# Run 20261030T052410-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [136 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [137 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [65981 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70586 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [70589 ms] **Restart the BMC** (orchestrator): step 2 started
- [70589 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [127974 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [128863 ms] **Restart the BMC** (orchestrator): passed
- [128866 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [130083 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [130083 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [130084 ms] **Restart the BMC** (orchestrator): step 4 started
- [130084 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [130273 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T05:26:20+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [214858 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [222901 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [223750 ms] **Restart the BMC** (orchestrator): passed
- [223751 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [224865 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [224865 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
