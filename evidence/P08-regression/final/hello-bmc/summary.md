# Run 20261027T210557-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [125 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [126 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [62562 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [63349 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [63349 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [63350 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [64604 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [64604 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [64605 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [64720 ms] **A health reading was read from the BMC** (dbus): memory/free = 814206976.0
- [64720 ms] **Read a health reading from the BMC** (orchestrator): passed
- [64720 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
- [64877 ms] **The log entry now exists** (dbus): entry 2
- [64878 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T21:07:01+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
