# Run 20261022T061153-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [131 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [131 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54767 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [60439 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [60441 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [61251 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [63101 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [63101 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [63101 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
