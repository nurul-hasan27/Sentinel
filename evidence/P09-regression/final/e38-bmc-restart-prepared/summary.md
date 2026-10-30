# Run 20261030T050104-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [131 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [132 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [65148 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [65651 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [65653 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [65678 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [65679 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [65680 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [65687 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [65688 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [65688 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [65691 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [66020 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [66659 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [68618 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [71850 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [88190 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [88191 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [98987 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 55.8 C
- [150644 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [150694 ms] **the host-side watchdog is switched off** (emulator): 55.3 C
- [157673 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [164132 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.3 C
- [164132 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.3 C
- [166146 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.2 C
- [167964 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [169454 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.2 C
- [169550 ms] **The BMC is back after 92.3 s; the rack peaked at 55.77 C** (orchestrator): host work kept
- [169550 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
