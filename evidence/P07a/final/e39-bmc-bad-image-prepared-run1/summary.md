# Run 20261024T231448-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [280 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [280 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [52181 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [57415 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [57423 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [57504 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [57504 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [57505 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [57513 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [57514 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [57515 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [58139 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [58216 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [58312 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [58368 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [90526 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 55.6 C
- [365098 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.8 s
- [431691 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [435393 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [435505 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [435506 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [447526 ms] **The BMC answers again from image B** (orchestrator): 389.2 s from power-on
- [450102 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [450528 ms] **Blind window of 389.2 s: the model rack peaked at 55.63 C** (orchestrator): host work kept
- [450530 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [450533 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [450987 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [450988 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
