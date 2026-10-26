# Run 20261026T140139-e37-bmc-restart-classic — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [310 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [311 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [71519 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [98497 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [98504 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [98549 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [98549 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [98550 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [98560 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [98560 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [98560 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. Now the BMC is restarted with no preparation at all.
- [98565 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [98565 ms] **No preparation: the BMC is simply restarted (the classic way)** (orchestrator): no handover
- [103607 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [105662 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.9 C
- [120390 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [120392 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [163707 ms] **the rack reached 70 C: the host protects itself** (emulator): 70.9 C
- [163710 ms] **the host stopped its work at 71 C; 62 s of work completed** (emulator): 70.9 C
- [288028 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [292205 ms] **the BMC is back; the fans now run at 60 %** (emulator): 135.2 C
- [308532 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [311670 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [311708 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [311794 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [311836 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [311940 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [312047 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [349444 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 109.0 C
- [356811 ms] **the BMC is back; the fans now run at 60 %** (emulator): 113.0 C
- [370381 ms] **The BMC is back after 191.0 s; the rack peaked at 135.25 C** (orchestrator): host work LOST (thermal trip)
- [370382 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [370903 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 107.7 C
