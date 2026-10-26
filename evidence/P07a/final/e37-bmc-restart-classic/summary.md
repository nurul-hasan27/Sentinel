# Run 20261026T134308-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [344 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [345 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [69379 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [86545 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [86552 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [86603 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [86603 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [86605 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [86614 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [86614 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [86614 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [86619 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [86619 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [92306 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [94121 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 42.1 C
- [96121 ms] **the BMC is back; the fans now run at 60 %** (emulator): 43.1 C
- [101880 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 44.9 C
- [106986 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [106987 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [153367 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.6 C
- [153368 ms] **the host stopped its work at 71 C; 63 s of work completed** (emulator): 70.6 C
- [229329 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [229401 ms] **the BMC is back; the fans now run at 60 %** (emulator): 108.7 C
- [247796 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [249422 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [249447 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [249540 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [249564 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [249630 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [249660 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [309696 ms] **The BMC is back after 7.1 s; the rack peaked at 108.72 C** (orchestrator): host work LOST (thermal trip)
- [309697 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
