# Run 20261021T040301-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [107 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [108 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49517 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66589 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66591 ms] **Restart the BMC** (orchestrator): step 2 started
- [66591 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [114289 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [118933 ms] **Restart the BMC** (orchestrator): passed
- [118934 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [119643 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [119643 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [119645 ms] **Restart the BMC** (orchestrator): step 4 started
- [119645 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [211979 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [215833 ms] **Restart the BMC** (orchestrator): passed
- [215835 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [216353 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [216353 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
