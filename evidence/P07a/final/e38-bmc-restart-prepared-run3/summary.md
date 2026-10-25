# Run 20261025T202815-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [124 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54537 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70292 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:29:19+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73938 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [73940 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [73970 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [73970 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [73971 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [73978 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [73978 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [73978 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [73981 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [74129 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [74147 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [77689 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.5 C
- [79161 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [97506 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [97507 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [107469 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 55.4 C
- [158950 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [160161 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.2 C
- [160162 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [161087 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [164145 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [164241 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:29:19+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" }, { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-25T20:30:56+00:00", "Message": "The health of resource `Sentinel facility response leak-critical (caught up after BMC restart: Moisture)` has changed to Critical.", "MessageArgs": [ "Sentinel facility response leak-critical (caught up after BMC restart: Moisture)", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" } ], "Id": "4", "Name": "Event Log" }
- [168182 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [169900 ms] **The BMC is back after 81.0 s; the rack peaked at 55.43 C** (orchestrator): host work kept
- [169900 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [170763 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.1 C
