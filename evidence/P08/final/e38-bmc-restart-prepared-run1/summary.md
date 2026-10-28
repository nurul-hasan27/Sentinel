# Run 20261027T223015-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [127 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [127 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [73923 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [76427 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [76431 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [76470 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [76470 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [76471 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [76478 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [76479 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [76479 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [76483 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [76658 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [76681 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [78155 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T22:31:33+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [79139 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.5 C
- [81701 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [98162 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [98162 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [108482 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 54.8 C
- [162817 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [162905 ms] **the host-side watchdog is switched off** (emulator): 54.9 C
- [169674 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [183246 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 54.9 C
- [183248 ms] **the BMC is back; the fans now run at 100 %** (emulator): 54.9 C
- [185256 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 54.9 C
- [186901 ms] **the BMC is back; the fans now run at 100 %** (emulator): 54.9 C
- [188026 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [190156 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 54.9 C
- [190180 ms] **The BMC is back after 105.2 s; the rack peaked at 54.95 C** (orchestrator): host work kept
- [190180 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [190969 ms] **the BMC is back; the fans now run at 100 %** (emulator): 54.9 C
