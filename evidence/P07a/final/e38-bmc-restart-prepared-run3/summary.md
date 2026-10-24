# Run 20261024T225034-e38-bmc-restart-prepared — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [175 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [175 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [92869 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [100596 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [100603 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [100652 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [100652 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [100654 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): step 3 started
- [100663 ms] **The pretend rack and host start (a model, not real hardware)** (orchestrator): fans stop when the BMC is gone: stop
- [100663 ms] **Start or read the pretend rack: how hot it is, whether the host's work is still running, and what the host's watchdog says** (orchestrator): passed
- [100663 ms] **Presenter pause** (orchestrator): The model rack is running at 40 C. The Coordinator prepares, then the BMC restarts.
- [100667 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): step 5 started
- [101862 ms] **the host-side watchdog is armed: alarm after 30 s of BMC silence** (emulator): 40.2 C
- [101950 ms] **The Coordinator prepares for the restart: allow, rack armed** (orchestrator): cursor 0
- [105591 ms] **The BMC restart begins (same image; a real self-update would also write the new image first)** (orchestrator): reboot
- [107382 ms] **the BMC stopped answering; the fans now run at 0 %** (emulator): 41.6 C
- [122275 ms] **A leak starts in the cooling unit while the BMC is away (simulator)** (orchestrator): Moisture: Critical
- [122277 ms] **Cooling unit leak detector Moisture is Critical (simulator)** (emulator): Critical
- [137841 ms] **ALARM: the BMC has been silent for 30 s; the host forces the fans to the safe duty** (emulator): 56.2 C
- [243969 ms] **Cooling valve set to 0 % open (simulator)** (emulator): closed
- [244977 ms] **the host-side watchdog is switched off** (emulator): 55.2 C
- [269518 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [274195 ms] **the BMC answers again; the watchdog stands down once the BMC commands the fans** (emulator): 55.1 C
- [274197 ms] **the BMC is back; the fans now run at 100 %** (emulator): 55.1 C
- [294816 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [295903 ms] **The BMC is back after 168.5 s; the rack peaked at 56.19 C** (orchestrator): host work kept
- [295904 ms] **Restart the BMC the way a BMC self-update would, and measure what happens while nobody is watching the rack** (orchestrator): passed
- [297202 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [297205 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [297206 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [297207 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [297207 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [297208 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
