# Run 20261024T222316-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [361 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [361 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66631 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [78511 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [78517 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [78580 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [78580 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [78582 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [78592 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [78592 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [78593 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [78595 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [78595 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [83338 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.1 C
- [83632 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [100167 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [100171 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [141110 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.0 C
- [141111 ms] **the host stopped its work at 70 C; 59 s of work completed** (emulator): 70.0 C
- [192413 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [193134 ms] **the BMC is back; the fans now run at 60 %** (emulator): 96.1 C
- [210919 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [233154 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 89.2 C
- [240657 ms] **the BMC is back; the fans now run at 60 %** (emulator): 93.4 C
- [271676 ms] **The BMC is back after 110.0 s; the rack peaked at 96.1 C** (orchestrator): host work LOST (thermal trip)
- [271678 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
