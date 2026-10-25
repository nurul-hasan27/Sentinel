# Run 20261025T055334-e17a-first-login-default — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51647 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56661 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56664 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [58277 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [58791 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [58792 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [58792 ms] **Factory password works as it is: never forced to change** (orchestrator): PasswordChangeRequired=False; GET /redfish/v1/Systems -> HTTP 200
- [58792 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
