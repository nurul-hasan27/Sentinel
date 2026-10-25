# Run 20261025T185452-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [113 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [113 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [48152 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62417 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [62419 ms] **Restart the BMC** (orchestrator): step 2 started
- [62419 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [109158 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [113945 ms] **Restart the BMC** (orchestrator): passed
- [113947 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [114789 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [114790 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [114791 ms] **Restart the BMC** (orchestrator): step 4 started
- [114791 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [214832 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [217502 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [221847 ms] **Restart the BMC** (orchestrator): passed
- [221852 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [223008 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [223008 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
