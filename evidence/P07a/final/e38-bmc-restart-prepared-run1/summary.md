# Run 20261025T202218-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [132 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47290 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62733 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [62735 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [62773 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [62773 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [62774 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [62781 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [62781 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [62782 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [62785 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [62938 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [62969 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [67996 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [70429 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.5 C
- [84025 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [84026 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [100943 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.7 C
- [146215 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.8 C
- [146216 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.8 C
- [147705 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [148336 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [153304 ms] **the host-side watchdog is switched off** (emulator): 55.7 C
- [153382 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:24:48+00:00", "Message": "The health of resource `Sentinel facility response leak-critical (caught up after BMC restart: Moisture)` has changed to Critical.", "MessageArgs": [ "Sentinel facility response leak-critical (caught up after BMC restart: Moisture)", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" } ], "Id": "3", "Name": "Event Log" }
- [158331 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [159639 ms] **The BMC is back after 76.4 s; the rack peaked at 56.72 C** (orchestrator): host work kept
- [159639 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
