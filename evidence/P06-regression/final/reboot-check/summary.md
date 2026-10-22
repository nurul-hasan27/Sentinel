# Run 20261021T162320-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [106 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [106 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56446 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [65659 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [65661 ms] **Restart the BMC** (orchestrator): step 2 started
- [65662 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [116100 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [119694 ms] **Restart the BMC** (orchestrator): passed
- [119700 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [120386 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [120387 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [120388 ms] **Restart the BMC** (orchestrator): step 4 started
- [120388 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [209535 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [214374 ms] **Restart the BMC** (orchestrator): passed
- [214380 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [214984 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [214984 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
