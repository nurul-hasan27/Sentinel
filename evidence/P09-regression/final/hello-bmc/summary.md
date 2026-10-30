# Run 20261030T051609-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [124 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66855 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69145 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T05:17:13+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73469 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [73470 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [73471 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [75701 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [75701 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [75702 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [75830 ms] **A health reading was read from the BMC** (dbus): memory/free = 800669696.0
- [75830 ms] **Read a health reading from the BMC** (orchestrator): passed
- [75830 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
