# Run 20261024T222123-e37-bmc-restart-classic — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [493 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [494 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54673 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [59646 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [59654 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [59736 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [59736 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [59737 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [59744 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [59744 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [59744 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [59746 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [59747 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [64799 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [70411 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 43.0 C
- [80334 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): EmitError: refusing invalid trace event: status: 'warn' is not one of ['ok', 'fail', 'skipped']
- [81278 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
