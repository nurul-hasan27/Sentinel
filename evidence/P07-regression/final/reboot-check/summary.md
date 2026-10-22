# Run 20261022T062343-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [117 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [118 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56080 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [81074 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [81076 ms] **Restart the BMC** (orchestrator): step 2 started
- [81077 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [138175 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [140726 ms] **Restart the BMC** (orchestrator): passed
- [140728 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [141304 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [141305 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [141306 ms] **Restart the BMC** (orchestrator): step 4 started
- [141306 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [241927 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [249251 ms] **Restart the BMC** (orchestrator): passed
- [249256 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [250041 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [250041 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
