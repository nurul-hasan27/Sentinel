# Run 20261022T025015-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [120 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [62992 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68211 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68215 ms] **Restart the BMC** (orchestrator): step 2 started
- [68215 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [120117 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [125213 ms] **Restart the BMC** (orchestrator): passed
- [125215 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [125821 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [125821 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [125823 ms] **Restart the BMC** (orchestrator): step 4 started
- [125823 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [211120 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [217057 ms] **Restart the BMC** (orchestrator): passed
- [217059 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [217771 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [217771 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
