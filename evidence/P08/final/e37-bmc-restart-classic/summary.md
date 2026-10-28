# Run 20261027T234935-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [227 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [227 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67841 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68675 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68680 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [68727 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [68728 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [68728 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [68738 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [68738 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [68739 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [68742 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [68742 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [68989 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T23:50:44+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [73021 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.0 C
- [73769 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [89595 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [89601 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [132083 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.5 C
- [132087 ms] **the host stopped its work at 70 C; 60 s of work completed** (emulator): 70.5 C
- [173507 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [179954 ms] **the BMC is back; the fans now run at 60 %** (emulator): 95.1 C
- [180768 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [184444 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [184480 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [184556 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [184563 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [184628 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [184646 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [211117 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 89.9 C
- [215858 ms] **the BMC is back; the fans now run at 60 %** (emulator): 91.9 C
- [220863 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 90.9 C
- [222858 ms] **the BMC is back; the fans now run at 60 %** (emulator): 91.9 C
- [242679 ms] **The BMC is back after 105.7 s; the rack peaked at 95.08 C** (orchestrator): host work LOST (thermal trip)
- [242680 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [243326 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 88.6 C
