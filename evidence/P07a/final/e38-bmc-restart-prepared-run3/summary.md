# Run 20261026T141757-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [249 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [249 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [72069 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [96267 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [96274 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [96325 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [96326 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [96327 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [96336 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [96336 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [96337 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [96341 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [96642 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.0 C
- [96687 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [99818 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [102657 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.2 C
- [122079 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [122084 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [132777 ms] **ALARM: the BMC has been silent for 31 s; the host forces the fans to the safe duty** (emulator): 56.2 C
- [243394 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [243591 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [259474 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [262867 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.1 C
- [262868 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.1 C
- [277652 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [278794 ms] **The BMC is back after 163.1 s; the rack peaked at 56.22 C** (orchestrator): host work kept
- [278795 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [279717 ms] **the BMC stopped answering; the fans now run at 100 %** (emulator): 55.1 C
- [280127 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [280128 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [280128 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [280129 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [280130 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [280130 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
