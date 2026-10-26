# Run 20261026T021141-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [48929 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62029 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [62031 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [62064 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [62064 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [62065 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [62072 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [62072 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [62074 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [63948 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [64217 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [64248 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [66127 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.7 C
- [96298 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.8 C
- [370578 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [426413 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [426423 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [426534 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [426534 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [429276 ms] **The BMC answers again from image B** (orchestrator): 365.0 s from power-on
- [432278 ms] **Blind window of 365.0 s: the model rack peaked at 55.76 C** (orchestrator): host work kept
- [432305 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [432314 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [434373 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [434373 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
