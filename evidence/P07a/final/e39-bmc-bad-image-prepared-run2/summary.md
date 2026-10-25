# Run 20261025T203835-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45046 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [60959 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [60960 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [60993 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [60993 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [60994 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [61001 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [61002 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [61004 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [61272 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [61298 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [61322 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [63015 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [93206 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.2 C
- [367652 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [418012 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [418054 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [418113 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [418113 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [421759 ms] **The BMC answers again from image B** (orchestrator): 360.4 s from power-on
- [423924 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [424762 ms] **Blind window of 360.4 s: the model rack peaked at 55.22 C** (orchestrator): host work kept
- [424773 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [424777 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [426877 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [428068 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [428068 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [428084 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
