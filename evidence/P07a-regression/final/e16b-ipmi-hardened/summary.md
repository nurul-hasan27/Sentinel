# Run 20261025T043648-e16b-ipmi-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [134 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [134 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50156 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [50158 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [51131 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [51438 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [51487 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [51488 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [53873 ms] **A new password was set for root** (redfish): HTTP 204
- [55434 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [59673 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [59683 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [60145 ms] **No IPMI daemon with the known weak default in this image** (orchestrator): not present
- [63413 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [63413 ms] **IPMI over the network is closed (UDP 623 not listening)** (orchestrator): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [63413 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
