# Run 20261025T140058-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56139 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [64425 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64430 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [64471 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [64471 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [64472 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [64481 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [64481 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [64481 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [64484 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [65971 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.5 C
- [66006 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [70556 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.2 C
- [71013 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [86158 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [86158 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [101182 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.6 C
- [156282 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [156457 ms] **the host-side watchdog is switched off** (emulator): 55.6 C
- [166458 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [166530 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.5 C
- [166531 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.5 C
- [173313 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [175428 ms] **The BMC is back after 95.5 s; the rack peaked at 56.55 C** (orchestrator): host work kept
- [175428 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
