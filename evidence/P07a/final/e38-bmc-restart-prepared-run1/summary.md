# Run 20261024T224324-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [327 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [327 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56451 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62927 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [62934 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [62984 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [62984 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [62985 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [62993 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [62993 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [62993 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [62996 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [63395 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [63433 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [68441 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [74730 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.4 C
- [87715 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [87717 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [104486 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 57.2 C
- [165815 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [165886 ms] **the host-side watchdog is switched off** (emulator): 55.8 C
- [174784 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [175776 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.7 C
- [175776 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.7 C
- [186135 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [186835 ms] **The BMC is back after 107.5 s; the rack peaked at 57.25 C** (orchestrator): host work kept
- [186835 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [187540 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:08:51+00:00", "Message": "The health of resource `Sentinel facility response leak-critical (caught up after BMC restart: Moisture)` has changed to Critical.", "MessageArgs": [ "Sentinel facility response leak-critical (caught up after BMC restart: Moisture)", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" }, { "Context": "", "EventId": "3", "EventTimestamp": "2026-07-23T17:09:08+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
