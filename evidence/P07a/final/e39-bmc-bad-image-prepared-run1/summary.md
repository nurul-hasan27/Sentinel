# Run 20261025T050739-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [131 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [131 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49199 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54265 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54267 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [54296 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [54297 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [54298 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [54304 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [54305 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [54306 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [54904 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [54965 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [54990 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [54990 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [87188 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.6 C
- [361322 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [410160 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [413624 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [413625 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [415033 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [426439 ms] **The BMC answers again from image B** (orchestrator): 371.4 s from power-on
- [429441 ms] **Blind window of 371.4 s: the model rack peaked at 55.56 C** (orchestrator): host work kept
- [429446 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [429447 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [429731 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [429731 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
