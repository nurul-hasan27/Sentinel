# Run 20261022T053830-e17a-first-login-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [117 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [60030 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [60031 ms] **Presenter pause** (orchestrator): The BMC is up, but SSH is closed to the factory password: it has expired. Only the web interface's password-change page is open.
- [60033 ms] **Is the factory password forced to change at first login?** (orchestrator): step 3 started
- [61771 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [62302 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62356 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [62356 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [65490 ms] **A new password was set for root** (redfish): HTTP 204
- [68915 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [72712 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
