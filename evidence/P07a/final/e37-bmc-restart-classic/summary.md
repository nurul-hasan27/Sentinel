# Run 20261025T135705-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [124 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [125 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50749 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [58069 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [58074 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [58126 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [58126 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [58127 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [58135 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [58135 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [58135 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [58138 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [58138 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [63163 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [68847 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 43.2 C
- [78579 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [78580 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [123503 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.4 C
- [123504 ms] **the host stopped its work at 70 C; 62 s of work completed** (emulator): 70.4 C
- [155804 ms] **the BMC is back; the fans now run at 60 %** (emulator): 86.4 C
- [156356 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [166220 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [168802 ms] **The log entry now exists** (dbus): entry 4
- [168809 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T13:59:53+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [170791 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [170825 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [170883 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [170900 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [170955 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [170968 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [227904 ms] **The BMC is back after 91.4 s; the rack peaked at 86.4 C** (orchestrator): host work LOST (thermal trip)
- [227906 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
