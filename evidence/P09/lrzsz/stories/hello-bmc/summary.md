# Run 20261101T211309-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [198 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [199 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68181 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69126 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [69126 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [69128 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [72625 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [72626 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [72627 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [74172 ms] **A health reading was read from the BMC** (dbus): memory/free = 801857536.0
- [74173 ms] **Read a health reading from the BMC** (orchestrator): passed
- [74173 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
- [74522 ms] **The log entry now exists** (dbus): entry 2
- [74523 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T21:14:22+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
