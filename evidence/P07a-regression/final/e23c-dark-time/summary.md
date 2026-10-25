# Run 20261025T015414-e23c-dark-time — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [152 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [152 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [68123 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [79296 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [79408 ms] **Measure how long something is out of service** (orchestrator): step 2 started
- [216903 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [229159 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [400437 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [439212 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [595877 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [615067 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [616064 ms] **BMC reboot x3: web interface unreachable 147.1 s (median)** (orchestrator): redfish [129.6, 170.5, 147.1], ssh [142.8, 200.8, 166.2]
- [616065 ms] **Measure how long something is out of service** (orchestrator): passed
- [616072 ms] **Measure how long something is out of service** (orchestrator): step 3 started
- [709703 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [726316 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [804311 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [812342 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [908489 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [919662 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [920572 ms] **BMC soft-reboot x3: web interface unreachable 88.2 s (median)** (orchestrator): redfish [91.3, 75.0, 88.2], ssh [104.0, 81.2, 100.3]
- [920572 ms] **Measure how long something is out of service** (orchestrator): passed
