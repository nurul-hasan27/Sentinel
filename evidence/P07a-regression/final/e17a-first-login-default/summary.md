# Run 20261025T122025-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [126 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [127 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57953 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [69487 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [69490 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [70086 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [70468 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [70468 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [70468 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
