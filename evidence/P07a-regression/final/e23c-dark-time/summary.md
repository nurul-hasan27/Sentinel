# Run 20261025T235352-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [115 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [116 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54589 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61934 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61950 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [145336 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [154260 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [240286 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [248260 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [331109 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [332807 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [337488 ms] **BMC reboot x3: web interface unreachable 79.0 s (median)** (orchestrator): redfish [79.4, 77.2, 79.0], ssh [85.7, 86.2, 76.7]
- [337488 ms] **Measure how long something is out of service** (orchestrator): passed
- [337496 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [391863 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [398741 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [453634 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [461935 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [514066 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [515121 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [520236 ms] **BMC soft-reboot x3: web interface unreachable 54.3 s (median)** (orchestrator): redfish [54.5, 54.3, 49.5], ssh [57.3, 59.0, 47.7]
- [520236 ms] **Measure how long something is out of service** (orchestrator): passed
