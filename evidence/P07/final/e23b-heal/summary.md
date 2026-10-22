# Run 20261022T051202-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [59359 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [74927 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T05:13:10+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [89188 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [89193 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [89338 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [99128 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [99129 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [99204 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [135072 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [135080 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [135247 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [146640 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [146643 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [146716 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [155370 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [155371 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [155373 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [176112 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [176140 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [176267 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [176272 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [176660 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root 304c8f566d47f1fc…
- [176660 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
