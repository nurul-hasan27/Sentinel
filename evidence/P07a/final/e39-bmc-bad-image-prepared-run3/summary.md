# Run 20261025T052220-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [136 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [136 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45389 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [53265 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [53267 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [53299 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [53300 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [53301 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [53308 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [53308 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [53310 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [53897 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [53982 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [54009 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [54010 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [86174 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.6 C
- [360348 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [415971 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [415973 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [418591 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [419935 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [421193 ms] **The BMC answers again from image B** (orchestrator): 367.2 s from power-on
- [424195 ms] **Blind window of 367.2 s: the model rack peaked at 55.56 C** (orchestrator): host work kept
- [424200 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [424203 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [428059 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [428059 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
