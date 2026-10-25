# Run 20261025T015048-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [170 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [170 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [69488 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [81076 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [81094 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [83307 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [96677 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [97941 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [97945 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [98216 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [103224 ms] **The log entry now exists** (dbus): entry 2
- [103269 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T01:52:26+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [104318 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [104350 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [104430 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [104439 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [104639 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [105521 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [156162 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [156167 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [156281 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [169220 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [169239 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [169338 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [179137 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [179138 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [179143 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [199719 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [199793 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [200001 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [200008 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [200539 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root 25fe6842f1b686b5…
- [200539 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
