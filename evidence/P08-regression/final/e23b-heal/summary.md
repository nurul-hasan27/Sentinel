# Run 20261027T203234-e23b-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68912 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70879 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T20:33:39+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [77642 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [77649 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 2 started
- [77798 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [83612 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [83613 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 3 started
- [83722 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [132342 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [132345 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [132444 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [146181 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [146183 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [146259 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [152275 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [152276 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [152278 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 7 started
- [172867 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [172892 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [173022 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [173027 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 8 started
- [173360 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root 9f89e124ee1b1f73…
- [173361 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
