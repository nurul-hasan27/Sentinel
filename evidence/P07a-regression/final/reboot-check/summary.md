# Run 20261025T123157-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [117 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57263 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68288 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68290 ms] **Restart the BMC** (orchestrator): step 2 started
- [68290 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [116174 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [119275 ms] **Restart the BMC** (orchestrator): passed
- [119279 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [119943 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [119943 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [119945 ms] **Restart the BMC** (orchestrator): step 4 started
- [119945 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [226994 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [233911 ms] **Restart the BMC** (orchestrator): passed
- [233917 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [234919 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [234920 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
