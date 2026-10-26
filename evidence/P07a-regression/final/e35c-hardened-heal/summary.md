# Run 20261026T024700-e35c-hardened-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [117 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [48715 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [48716 ms] **Presenter pause** (orchestrator): The hardened BMC is up, but the factory password has expired: SSH stays closed until the administrator sets a new one.
- [48718 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [49760 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [49815 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [50023 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [50023 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [50766 ms] **A new password was set for root** (redfish): HTTP 204
- [51171 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [60526 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-07-23T17:07:46+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [62939 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [62945 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [63088 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [71434 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [71436 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [71522 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [126119 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [126126 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 6 started
- [126267 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [137390 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [137392 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 7 started
- [137465 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [145957 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [145958 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [145961 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 9 started
- [166414 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [166419 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [166540 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [166545 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 10 started
- [166891 ms] **Ledger verified** (ssh): LEDGER OK: 23 entries, 1 signed checkpoint(s) verified, root 75b1f37c2495c124…
- [166891 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
