# Run 20261024T224637-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [139 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [139 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54290 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [76903 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:07:59+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [78720 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [78723 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [78773 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [78773 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [78775 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [78785 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [78785 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [78785 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [78788 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [79054 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [79110 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [83597 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.8 C
- [84120 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [100638 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [100639 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [113806 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.9 C
- [192456 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [192632 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [216150 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [216914 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.2 C
- [216914 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [229294 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [230428 ms] **The BMC is back after 135.2 s; the rack peaked at 55.91 C** (orchestrator): host work kept
- [230428 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [231337 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.1 C
