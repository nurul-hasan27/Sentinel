# Run 20261022T014116-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [120 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57381 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61404 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61407 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [62083 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [68304 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [75055 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [75057 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [75302 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [76678 ms] **The log entry now exists** (dbus): entry 2
- [76746 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T01:42:27+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [78970 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [78988 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [79074 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [79074 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [79134 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [79149 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [133030 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [133033 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [133109 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [144542 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [144544 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [144620 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [150556 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [150556 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [150560 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [171334 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [171393 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [171547 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [171552 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [171938 ms] **Ledger verified** (ssh): LEDGER OK: 24 entries, 1 signed checkpoint(s) verified, root 21bf2df6ef764c7c…
- [171939 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
