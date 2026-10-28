# Run 20261028T001027-e39-bmc-bad-image-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [155 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [155 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [77992 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [86743 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [86748 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [86790 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [86790 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [86791 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [86801 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [86801 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [86803 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 4 started
- [87112 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [87169 ms] **The Coordinator prepares before the damaged image is installed: allow** (orchestrator): rack armed
- [87220 ms] **The BMC is switched on from image A (damaged: zero-boot)** (orchestrator): p07a-damaged-epared.static.mtd
- [87307 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.1 C
- [119397 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 55.4 C
- [393643 ms] **Image A never answered within 300 s: the bench's watchdog switches to image B** (orchestrator): 306.4 s
- [453725 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [474647 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.0 C
- [474648 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.0 C
- [474962 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [475815 ms] **The BMC answers again from image B** (orchestrator): 388.6 s from power-on
- [477294 ms] **The log entry now exists** (dbus): entry 2
- [477325 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:18:24+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [477329 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-28T00:18:24+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [477964 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [478009 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [478046 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [478056 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [478117 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [478136 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [478817 ms] **Blind window of 388.6 s: the model rack peaked at 55.42 C** (orchestrator): host work kept
- [478821 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [478825 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [479123 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [479123 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
