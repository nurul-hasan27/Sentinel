# Run 20261027T230919-e35c-hardened-heal — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70345 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [70347 ms] **Presenter pause** (orchestrator): The hardened BMC is up, but the factory password has expired: SSH stays closed until the administrator sets a new one.
- [70349 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [71003 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [71059 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71301 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [71301 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [72132 ms] **A new password was set for root** (redfish): HTTP 204
- [73228 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [73420 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T23:10:26+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [74766 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [74771 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 4 started
- [74909 ms] **Fault on the BMC: coordinator killed** (orchestrator): coordinator-killed
- [80556 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [80557 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 5 started
- [80629 ms] **Fault on the BMC: coordinator stopped** (orchestrator): coordinator-stopped
- [133410 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [133424 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 6 started
- [133490 ms] **Fault on the BMC: rules file** (orchestrator): rules-file
- [144574 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [144577 ms] **Break something on the BMC and watch it repair itself** (orchestrator): step 7 started
- [144652 ms] **Fault on the BMC: trust file** (orchestrator): trust-file
- [150637 ms] **Break something on the BMC and watch it repair itself** (orchestrator): passed
- [150637 ms] **Presenter pause** (orchestrator): Everything was broken and repaired. The Coordinator must still decide correctly, and the evidence must be intact.
- [150641 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 9 started
- [171479 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [171509 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [171640 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [171647 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 10 started
- [172012 ms] **Ledger verified** (ssh): LEDGER OK: 26 entries, 1 signed checkpoint(s) verified, root 291c8d6d0ba4e467…
- [172012 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
