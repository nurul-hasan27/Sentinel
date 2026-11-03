# Run 20261101T064105-e35c-hardened-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [128 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [129 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67001 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [67002 ms] **Presenter pause** (orchestrator): The hardened BMC is up, but the factory password has expired: SSH stays closed until the administrator sets a new one.
- [67004 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [70779 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [71459 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71504 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [71504 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [72652 ms] **A new password was set for root** (redfish): HTTP 204
- [73009 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [73186 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T06:42:12+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [74381 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [74387 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [74503 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [83463 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [83464 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [83583 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [136474 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [136475 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 6 started
- [136574 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [148324 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [148326 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 7 started
- [148400 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [156663 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [156663 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [156666 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 9 started
- [177358 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [177365 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [177544 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [177548 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 10 started
- [178044 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root b2a42e0d45ab4fd9…
- [178045 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
