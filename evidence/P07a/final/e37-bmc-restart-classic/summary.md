# Run 20261026T014325-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [114 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [115 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51319 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [63995 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [63997 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [64026 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [64026 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [64027 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [64036 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [64036 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [64036 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [64039 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [64039 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [68152 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [70837 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.8 C
- [84459 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [84459 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [128540 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.7 C
- [128541 ms] **the host stopped its work at 71 C; 61 s of work completed** (emulator): 70.7 C
- [179476 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [182376 ms] **the BMC is back; the fans now run at 60 %** (emulator): 97.8 C
- [197046 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [203861 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [203939 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [204055 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [204115 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [204208 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [204243 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [237578 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 88.2 C
- [239330 ms] **the BMC is back; the fans now run at 60 %** (emulator): 89.2 C
- [259630 ms] **The BMC is back after 114.1 s; the rack peaked at 97.8 C** (orchestrator): host work LOST (thermal trip)
- [259633 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
