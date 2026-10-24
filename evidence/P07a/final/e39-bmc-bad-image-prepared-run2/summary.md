# Run 20261024T232225-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [189 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [190 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [64179 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70766 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [70784 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [70955 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [70955 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [70957 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [70972 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [70973 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [70975 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [72990 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.2 C
- [74624 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [74627 ms] **the BMC is back; the fans now run at 100 %** (emulator): 41.2 C
- [75531 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [75576 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [75580 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.6 C
- [105761 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.1 C
- [382082 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.5 s
- [462349 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [464133 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [464230 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [464230 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [478202 ms] **The BMC answers again from image B** (orchestrator): 402.6 s from power-on
- [481203 ms] **Blind window of 402.6 s: the model rack peaked at 56.13 C** (orchestrator): host work kept
- [481219 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [481225 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [481675 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [481675 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [482457 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [482563 ms] **The log entry now exists** (dbus): entry 2
