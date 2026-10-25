# Run 20261025T140400-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45343 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61678 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61679 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [61717 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [61717 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [61718 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [61725 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [61725 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [61725 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [61728 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [62791 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [63728 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [64009 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [65685 ms] **the BMC is back; the fans now run at 100 %** (emulator): 41.1 C
- [67782 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [69781 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.0 C
- [84131 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [84132 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [101133 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 57.7 C
- [141856 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [141924 ms] **the host-side watchdog is switched off** (emulator): 56.4 C
- [144717 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [148901 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 56.2 C
- [148901 ms] **the BMC is back; the fans now run at 100 %** (emulator): 56.2 C
- [155402 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [157554 ms] **The BMC is back after 84.4 s; the rack peaked at 57.72 C** (orchestrator): host work kept
- [157554 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
