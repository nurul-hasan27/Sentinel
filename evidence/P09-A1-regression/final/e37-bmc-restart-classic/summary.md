# Run 20261101T032052-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [133 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [134 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [71758 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72813 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [72815 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [72971 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [72971 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [72972 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [72981 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [72981 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [72981 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [72984 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [72985 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [74547 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T03:22:06+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75443 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 40.7 C
- [78019 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [93495 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [93495 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [135090 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.0 C
- [135091 ms] **the host stopped its work at 70 C; 59 s of work completed** (emulator): 70.0 C
- [164209 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [174410 ms] **the BMC is back; the fans now run at 60 %** (emulator): 89.6 C
- [175323 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [177721 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [177736 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [177818 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [177818 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [177891 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [177905 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [205424 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 85.7 C
- [208022 ms] **the BMC is back; the fans now run at 60 %** (emulator): 86.7 C
- [212845 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 86.1 C
- [214836 ms] **the BMC is back; the fans now run at 60 %** (emulator): 87.1 C
- [237215 ms] **The BMC is back after 96.4 s; the rack peaked at 89.61 C** (orchestrator): host work LOST (thermal trip)
- [237215 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [237762 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 84.5 C
