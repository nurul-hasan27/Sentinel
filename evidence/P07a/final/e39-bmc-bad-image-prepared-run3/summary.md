# Run 20261025T204549-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47912 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61773 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61776 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [61810 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [61810 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [61811 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [61818 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [61818 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [61820 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [62669 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [62693 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [62720 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [62720 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [94912 ms] **ALARM: the BMC has been silent for 32 s; the host forces the fans to the safe duty** (emulator): 55.7 C
- [369053 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [426769 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [427428 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [427428 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [428224 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [438327 ms] **The BMC answers again from image B** (orchestrator): 375.6 s from power-on
- [441329 ms] **Blind window of 375.6 s: the model rack peaked at 55.67 C** (orchestrator): host work kept
- [441338 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [441339 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [443940 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [444943 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [444943 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [444998 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
