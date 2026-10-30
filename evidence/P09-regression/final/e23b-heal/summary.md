# Run 20261030T024110-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [72585 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [73306 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [73312 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [73497 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [75015 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T02:42:25+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75024 ms] **The log entry now exists** (dbus): entry 2
- [76156 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [76178 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [76228 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [76233 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [76371 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [76408 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [79241 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [79243 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [79361 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [135645 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [135647 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [135715 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [146935 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [146936 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [146998 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [152949 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [152950 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [152954 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [173526 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [173540 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [173658 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [173662 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [173969 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root 46bcbff65b86607e…
- [173970 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
