# Run 20261027T231928-e35c-hardened-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [165 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [166 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [71059 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [71067 ms] **Presenter pause** (orchestrator): The hardened BMC is up, but the factory password has expired: SSH stays closed until the administrator sets a new one.
- [71072 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [71660 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [72274 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [72296 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [72296 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [73342 ms] **A new password was set for root** (redfish): HTTP 204
- [74056 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [74216 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T23:20:37+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75379 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [75385 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [75517 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [81430 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [81435 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [81580 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [138861 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [138864 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 6 started
- [138946 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [150722 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [150726 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 7 started
- [150806 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [159047 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [159048 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [159051 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 9 started
- [179639 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [179654 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [179814 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [179820 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 10 started
- [180319 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root fb048612eed08280…
- [180320 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
