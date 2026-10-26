# Run 20261026T135227-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [183 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [184 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68748 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [82963 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [82967 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [83009 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [83010 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [83011 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [83019 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [83019 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [83020 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [83024 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [85031 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.2 C
- [86531 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [86702 ms] **the BMC is back; the fans now run at 100 %** (emulator): 41.2 C
- [86774 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [91817 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [97894 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 43.5 C
- [100659 ms] **the BMC is back; the fans now run at 100 %** (emulator): 44.5 C
- [103448 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 45.1 C
- [110601 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [110602 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [131765 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 59.8 C
- [223594 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [223836 ms] **the host-side watchdog is switched off** (emulator): 56.1 C
- [236306 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [236671 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.8 C
- [236672 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.8 C
- [244758 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [247648 ms] **The BMC is back after 144.6 s; the rack peaked at 59.84 C** (orchestrator): host work kept
- [247649 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [248364 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.7 C
