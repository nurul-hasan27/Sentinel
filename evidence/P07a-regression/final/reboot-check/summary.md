# Run 20261026T002358-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50589 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56206 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56209 ms] **Restart the BMC** (orchestrator): step 2 started
- [56209 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [104762 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [112096 ms] **Restart the BMC** (orchestrator): passed
- [112106 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [113010 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [113010 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [113011 ms] **Restart the BMC** (orchestrator): step 4 started
- [113011 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [196337 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [198311 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [204891 ms] **Restart the BMC** (orchestrator): passed
- [204896 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [205764 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [205764 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
