# Run 20261025T235055-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [117 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [55853 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72426 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-25T23:52:01+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [81927 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [81932 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [82026 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [88967 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [88968 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [89580 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [131532 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [131534 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [131606 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [142691 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [142696 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [142757 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [151024 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [151024 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [151027 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [171626 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [171656 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [171848 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [171853 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [172151 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root 9c13f5a02329d112…
- [172151 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
