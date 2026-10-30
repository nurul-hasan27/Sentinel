# Run 20261030T032444-e34b-bmc-recover-kernel — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [125 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [198 ms] **The BMC is switched on from image A (damaged: zero-kernel)** (orchestrator): p07a-damaged-kernel.static.mtd
- [306668 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [373467 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [374457 ms] **The BMC answers again from image B** (orchestrator): 374.3 s from power-on
- [374482 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [374484 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [379407 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [379407 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [379722 ms] **The log entry now exists** (dbus): entry 2
- [379723 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T03:31:03+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
