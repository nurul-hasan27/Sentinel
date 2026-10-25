# Run 20261025T203110-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [55692 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [60904 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [60906 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [60938 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [60938 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [60939 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [60946 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [60946 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [60948 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [61767 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [61851 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [61877 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [63708 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.4 C
- [93870 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.4 C
- [368206 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [423124 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [423125 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [425746 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [427507 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [432885 ms] **The BMC answers again from image B** (orchestrator): 371.0 s from power-on
- [435888 ms] **Blind window of 371.0 s: the model rack peaked at 55.44 C** (orchestrator): host work kept
- [435894 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [435895 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [438488 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [439223 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [439223 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [439242 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [439752 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
