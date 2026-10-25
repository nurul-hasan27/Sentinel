# Run 20261025T201842-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [116 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49285 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54035 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54038 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [54069 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [54069 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [54070 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [54076 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [54077 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [54077 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [54080 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [54080 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [59142 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [63564 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.7 C
- [74243 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [74244 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [119198 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.5 C
- [119200 ms] **the host stopped its work at 71 C; 62 s of work completed** (emulator): 70.5 C
- [137415 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [139346 ms] **the BMC is back; the fans now run at 60 %** (emulator): 80.6 C
- [147681 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [149560 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [151134 ms] **The log entry now exists** (dbus): entry 3
- [151199 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T20:21:13+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [153006 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [153027 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [153084 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [153119 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [153157 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [153190 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [209639 ms] **The BMC is back after 75.6 s; the rack peaked at 80.57 C** (orchestrator): host work LOST (thermal trip)
- [209640 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [210333 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 77.7 C
