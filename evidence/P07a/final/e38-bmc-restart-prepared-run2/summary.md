# Run 20261025T202503-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [124 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [125 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [53374 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66822 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66825 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [66862 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [66862 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [66863 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [66871 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [66871 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [66871 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [66874 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [67054 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [67088 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [67617 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:26:10+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [71095 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.7 C
- [72110 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [87354 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [87355 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [100811 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 55.5 C
- [162066 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [168357 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [171384 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [172229 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.2 C
- [172229 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [184071 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [185553 ms] **The BMC is back after 104.4 s; the rack peaked at 55.53 C** (orchestrator): host work kept
- [185556 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
