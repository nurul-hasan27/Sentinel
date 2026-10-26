# Run 20261026T021901-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [152 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [152 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [53338 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [53341 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [53347 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [54989 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [55033 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [55378 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [55378 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [60168 ms] **A new password was set for root** (redfish): HTTP 204
- [63227 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [65440 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
