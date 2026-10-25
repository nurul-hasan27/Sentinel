# Run 20261025T051454-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [136 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [52190 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61976 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61977 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [62013 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [62013 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [62014 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [62022 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [62022 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [62024 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [62361 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [62414 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [62440 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [64035 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [94210 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.2 C
- [368773 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [421858 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [421859 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [421910 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [426624 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [432905 ms] **The BMC answers again from image B** (orchestrator): 370.5 s from power-on
- [435907 ms] **Blind window of 370.5 s: the model rack peaked at 55.22 C** (orchestrator): host work kept
- [435911 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [435912 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [439585 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [440113 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [440113 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [440217 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
