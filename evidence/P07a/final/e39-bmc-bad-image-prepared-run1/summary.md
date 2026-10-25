# Run 20261025T140924-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [115 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [116 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45269 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [52289 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [52292 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [52318 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [52318 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [52319 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [52327 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [52327 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [52329 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [52819 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [52906 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [52932 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [52932 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [85027 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.5 C
- [359232 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [406220 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [410818 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [410818 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [410840 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [423199 ms] **The BMC answers again from image B** (orchestrator): 370.3 s from power-on
- [426201 ms] **Blind window of 370.3 s: the model rack peaked at 55.47 C** (orchestrator): host work kept
- [426215 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [426219 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [428109 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [428110 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [428602 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
