# Run 20261026T135641-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [186 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [186 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [78180 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [92638 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [92646 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [92693 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [92693 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [92695 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [92704 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [92704 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [92704 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [92709 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [93185 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [93284 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [98341 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [99184 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.2 C
- [114857 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [114858 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [127824 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.3 C
- [228222 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [228308 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [241915 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [242549 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.2 C
- [242550 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [253815 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [255406 ms] **The BMC is back after 146.1 s; the rack peaked at 56.25 C** (orchestrator): host work kept
- [255406 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [255878 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.1 C
