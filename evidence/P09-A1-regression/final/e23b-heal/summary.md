# Run 20261101T010651-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [194 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [195 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70835 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72083 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [72090 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [72351 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [78296 ms] **The log entry now exists** (dbus): entry 2
- [78367 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T01:08:08+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [79430 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [79432 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [79576 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [80485 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [80519 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [80555 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [80578 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [80608 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [80624 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [136128 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [136131 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [136203 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [147548 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [147550 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [147612 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [155817 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [155817 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [155820 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [176287 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [176319 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [176519 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [176523 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [176905 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root f4cb578085e1bbec…
- [176905 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
