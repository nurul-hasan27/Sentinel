# Run 20261025T115726-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50284 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56263 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56270 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [56643 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [64993 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [67443 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [67445 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [67583 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [75040 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T11:58:38+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75047 ms] **The log entry now exists** (dbus): entry 2
- [75734 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [75769 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [75838 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75838 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [75890 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75895 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [131647 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [131661 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [131789 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [143425 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [143427 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [143502 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [151751 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [151751 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [151755 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [172420 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [172461 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [172576 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [172582 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [172997 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root f6231a1521b7f49f…
- [172997 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
