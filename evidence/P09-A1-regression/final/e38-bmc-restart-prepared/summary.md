# Run 20261101T032455-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [136 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70559 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71408 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [71410 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [71460 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [71460 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [71461 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [71472 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [71472 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [71473 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [71477 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [71748 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [71768 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [73639 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [73960 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T03:26:08+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73965 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [94892 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [94893 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [103644 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.2 C
- [162360 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [162409 ms] **the host-side watchdog is switched off** (emulator): 55.1 C
- [169270 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [177335 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.1 C
- [177336 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.1 C
- [179342 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.1 C
- [182953 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.1 C
- [185003 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [186087 ms] **The BMC is back after 110.0 s; the rack peaked at 55.21 C** (orchestrator): host work kept
- [186087 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
