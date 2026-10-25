# Run 20261025T123036-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [114 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [114 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47165 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [64991 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T12:31:36+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75265 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [75266 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [75267 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [75689 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [75689 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [75691 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [75812 ms] **A health reading was read from the BMC** (dbus): memory/free = 806764544.0
- [75812 ms] **Read a health reading from the BMC** (orchestrator): passed
- [75812 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
