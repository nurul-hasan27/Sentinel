# Run 20261021T161141-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [109 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [109 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51138 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [51139 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [51141 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [51855 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [53526 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [53526 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [54543 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [57031 ms] **A new password was set for root** (redfish): HTTP 204
- [57761 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [59004 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
