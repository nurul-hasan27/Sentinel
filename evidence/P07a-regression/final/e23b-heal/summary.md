# Run 20261025T182120-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [46565 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [52562 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [52568 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [52852 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [55972 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [62096 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [62097 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [62237 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [67642 ms] **The log entry now exists** (dbus): entry 2
- [67658 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T18:22:25+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [68349 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [68351 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [68445 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [68472 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [68509 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [68519 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [127618 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [127621 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [127762 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [141147 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [141149 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [141216 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [147113 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [147114 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [147117 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [167454 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [167457 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [167567 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [167572 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [167984 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root 0f9adeec9e15606f…
- [167984 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
