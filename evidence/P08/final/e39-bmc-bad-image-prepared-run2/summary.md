# Run 20261028T000128-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [146 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [146 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [77204 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [79895 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:02:42+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [107039 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [107049 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [107143 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [107144 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [107145 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [107197 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [107199 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [107205 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [107793 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [107902 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [107962 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [107966 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [140067 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.6 C
- [414296 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [486073 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [509575 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [509576 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [509576 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [512425 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:09:57+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [512440 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:09:57+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [522522 ms] **The BMC answers again from image B** (orchestrator): 414.6 s from power-on
- [525524 ms] **Blind window of 414.6 s: the model rack peaked at 55.56 C** (orchestrator): host work kept
- [525530 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [525535 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [526042 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [532365 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [532365 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [532399 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
