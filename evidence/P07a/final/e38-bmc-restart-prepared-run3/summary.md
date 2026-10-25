# Run 20261025T050409-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [136 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [136 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49668 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68874 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68876 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [68910 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [68910 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [68911 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [68918 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [68919 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [68919 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [68921 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [69233 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [69278 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [69406 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T05:05:18+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73699 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.8 C
- [74315 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [90839 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [90839 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [104394 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.1 C
- [172684 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [173012 ms] **the host-side watchdog is switched off** (emulator): 55.4 C
- [188416 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [190392 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.3 C
- [190393 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.3 C
- [201909 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [203535 ms] **The BMC is back after 117.0 s; the rack peaked at 56.15 C** (orchestrator): host work kept
- [203535 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
