# Run 20261022T062227-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [110 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [110 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [70040 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [71743 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [71743 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [71748 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [72650 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [72650 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [72651 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [73072 ms] **A health reading was read from the BMC** (dbus): memory/free = 852254720.0
- [73072 ms] **Read a health reading from the BMC** (orchestrator): passed
- [73072 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
