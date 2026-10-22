# Run 20261022T022157-e16b-ipmi-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [133 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [55526 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [55529 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [56194 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [56814 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [56815 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [56845 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [59723 ms] **A new password was set for root** (redfish): HTTP 204
- [61431 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [64768 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [64776 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): step 3 started
- [65378 ms] **No IPMI daemon with the known weak default in this image** (orchestrator): not present
- [73186 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Managers/bmc/NetworkProtocol
- [73187 ms] **IPMI over the network is closed (UDP 623 not listening)** (orchestrator): UDP 623 listening: False; Redfish IPMI.ProtocolEnabled: False
- [73187 ms] **Is the IPMI-over-network door open, and does it carry the known weak default?** (orchestrator): passed
