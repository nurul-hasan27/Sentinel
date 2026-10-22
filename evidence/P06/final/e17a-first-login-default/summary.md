# Run 20261021T161043-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [136 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [137 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51236 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [55941 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [55943 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [56549 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [57301 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [57301 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [57301 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [57511 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
