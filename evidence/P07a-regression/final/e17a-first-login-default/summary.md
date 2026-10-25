# Run 20261025T022123-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [160 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [161 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70153 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [90383 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [90391 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [91218 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [91479 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [91479 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [91479 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
