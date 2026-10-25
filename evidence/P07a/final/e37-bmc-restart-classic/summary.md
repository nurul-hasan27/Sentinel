# Run 20261025T045420-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [228 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [229 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [55697 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66407 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66409 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [66452 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [66452 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [66454 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [66462 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [66463 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [66463 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [66466 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [66466 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [71237 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.1 C
- [71497 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [87137 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [87137 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [129066 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.0 C
- [129068 ms] **the host stopped its work at 70 C; 59 s of work completed** (emulator): 70.0 C
- [153059 ms] **the BMC is back; the fans now run at 60 %** (emulator): 82.1 C
- [156199 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [165351 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [168432 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [168488 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [168548 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [168555 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [168603 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [168630 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [226733 ms] **The BMC is back after 83.8 s; the rack peaked at 82.1 C** (orchestrator): host work LOST (thermal trip)
- [226734 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
