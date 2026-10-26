# Run 20261026T014751-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [156 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [157 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51227 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [57872 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [57873 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [57902 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [57902 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [57903 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [57910 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [57910 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [57910 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [57914 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [59233 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [60439 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [65553 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [70313 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.5 C
- [85138 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [85139 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [99965 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 57.3 C
- [151122 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [151210 ms] **the host-side watchdog is switched off** (emulator): 56.0 C
- [153901 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [157804 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.9 C
- [157804 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.9 C
- [168710 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [169999 ms] **The BMC is back after 90.9 s; the rack peaked at 57.34 C** (orchestrator): host work kept
- [170000 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [170784 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.7 C
- [170872 ms] **The log entry now exists** (dbus): entry 4
- [170873 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-26T01:49:46+00:00", "Message": "The health of resource `Sentinel facility response leak-critical (caught up after BMC restart: Moisture)` has changed to Critical.", "MessageArgs": [ "Sentinel facility response leak-critical (caught up after BMC restart: Moisture)", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" }, { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-26T01:50:41+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "4", "Name": "Event Log" }
