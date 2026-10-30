# Run 20261030T045701-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [135 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [73468 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [74079 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [74081 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [74112 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [74112 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [74113 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [74121 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [74121 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [74121 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [74125 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [74125 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [76235 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.2 C
- [76963 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T04:58:18+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [79160 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [94229 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [94230 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [137355 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.8 C
- [137356 ms] **the host stopped its work at 71 C; 60 s of work completed** (emulator): 70.8 C
- [161139 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [174454 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [174692 ms] **the BMC is back; the fans now run at 60 %** (emulator): 89.4 C
- [176726 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [176738 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [176819 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [176835 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [176881 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [176895 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [206009 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 85.5 C
- [207593 ms] **the BMC is back; the fans now run at 60 %** (emulator): 86.6 C
- [213303 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 86.0 C
- [215056 ms] **the BMC is back; the fans now run at 60 %** (emulator): 87.0 C
- [236549 ms] **The BMC is back after 94.3 s; the rack peaked at 89.45 C** (orchestrator): host work LOST (thermal trip)
- [236549 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [236961 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 84.5 C
