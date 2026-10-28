# Run 20261027T235344-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [144 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [145 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67086 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [67858 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [67860 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [67909 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [67909 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [67914 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [67926 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [67927 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [67929 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [68127 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [68148 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [68174 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [69933 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [100032 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.2 C
- [374492 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [434711 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [449719 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [449720 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [450209 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [450919 ms] **The BMC answers again from image B** (orchestrator): 382.7 s from power-on
- [451726 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.0 C
- [453920 ms] **Blind window of 382.7 s: the model rack peaked at 55.18 C** (orchestrator): host work kept
- [453924 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [453930 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [457841 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [457841 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [457858 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [458661 ms] **The log entry now exists** (dbus): entry 2
- [458663 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:01:21+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
