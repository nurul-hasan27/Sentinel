# Run 20261026T015651-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [145 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [146 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49810 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [53185 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [53187 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [53218 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [53218 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [53219 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [53227 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [53227 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [53228 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [53929 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [54169 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [54201 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [54204 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [86416 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 55.7 C
- [360537 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [412941 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [412942 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [414088 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [415897 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [425188 ms] **The BMC answers again from image B** (orchestrator): 371.0 s from power-on
- [428190 ms] **Blind window of 371.0 s: the model rack peaked at 55.72 C** (orchestrator): host work kept
- [428209 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [428212 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [430245 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [430246 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
