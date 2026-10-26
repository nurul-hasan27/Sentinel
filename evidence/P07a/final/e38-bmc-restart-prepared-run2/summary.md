# Run 20261026T141302-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [188 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [189 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [74481 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [82428 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [82434 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [82484 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [82484 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [82486 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [82500 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [82500 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [82501 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [82506 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [83828 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [84384 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [90410 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [92677 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.1 C
- [93284 ms] **the BMC is back; the fans now run at 100 %** (emulator): 43.1 C
- [99483 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 44.0 C
- [108686 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [108687 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [129583 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 59.1 C
- [250388 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [250514 ms] **the host-side watchdog is switched off** (emulator): 55.5 C
- [264220 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [264547 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.4 C
- [264547 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.4 C
- [280403 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.3 C
- [281359 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.3 C
- [283367 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-26T14:17:09+00:00", "Message": "The health of resource `Sentinel facility response leak-critical (caught up after BMC restart: Moisture)` has changed to Critical.", "MessageArgs": [ "Sentinel facility response leak-critical (caught up after BMC restart: Moisture)", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" }, { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-26T14:17:43+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
- [286805 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [288193 ms] **The BMC is back after 175.0 s; the rack peaked at 59.05 C** (orchestrator): host work kept
- [288194 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
