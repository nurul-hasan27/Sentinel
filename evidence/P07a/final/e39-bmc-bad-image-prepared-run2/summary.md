# Run 20261026T020407-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [135 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [53689 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70501 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-26T02:05:13+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [78500 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [78505 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [78538 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [78539 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [78540 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [78547 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [78547 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [78548 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [78711 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [78735 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [78767 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [80559 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [110719 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.2 C
- [385105 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [432943 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [437360 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [437360 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [437374 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [440416 ms] **The BMC answers again from image B** (orchestrator): 361.6 s from power-on
- [443419 ms] **Blind window of 361.6 s: the model rack peaked at 55.21 C** (orchestrator): host work kept
- [443443 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [443444 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [445563 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [445624 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [447891 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [447891 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
