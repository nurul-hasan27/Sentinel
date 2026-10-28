# Run 20261027T223331-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [85997 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [87508 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [87513 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [87575 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [87575 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [87576 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [87584 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [87584 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [87585 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [87590 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [87858 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [87876 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [88977 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T22:35:00+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [90169 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [92031 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.7 C
- [109075 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [109076 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [122399 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 55.9 C
- [187550 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [187606 ms] **the host-side watchdog is switched off** (emulator): 55.3 C
- [198590 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [202369 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.2 C
- [202370 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [204377 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.2 C
- [206490 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [208444 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [209590 ms] **The BMC is back after 116.3 s; the rack peaked at 55.91 C** (orchestrator): host work kept
- [209590 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
