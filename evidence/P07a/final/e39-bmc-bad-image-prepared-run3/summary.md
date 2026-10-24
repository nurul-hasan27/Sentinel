# Run 20261024T233032-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [199 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [199 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67678 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [78834 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [78840 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [78886 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [78886 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [78888 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [78898 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [78898 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [78900 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [80904 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.2 C
- [81997 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [82028 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [82077 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [112173 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.8 C
- [388451 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [461827 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [477273 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [477331 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [477331 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [485063 ms] **The BMC answers again from image B** (orchestrator): 403.0 s from power-on
- [488065 ms] **Blind window of 403.0 s: the model rack peaked at 55.81 C** (orchestrator): host work kept
- [488084 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [488090 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [488581 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [488581 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
