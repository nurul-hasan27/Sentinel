# Run 20261025T142409-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [133 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [134 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47929 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54002 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54006 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [54039 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [54040 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [54041 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [54050 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [54050 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [54053 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [54601 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [54717 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [54750 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [54759 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [86868 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.5 C
- [361062 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.3 s
- [417295 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [417296 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [421980 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [422439 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [440850 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T14:31:29+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [440852 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T14:31:29+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [448925 ms] **The BMC answers again from image B** (orchestrator): 394.2 s from power-on
- [451926 ms] **Blind window of 394.2 s: the model rack peaked at 55.53 C** (orchestrator): host work kept
- [451941 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [451945 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [452257 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [452257 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
