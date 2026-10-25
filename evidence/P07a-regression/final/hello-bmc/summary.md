# Run 20261025T185344-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [114 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [114 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [47870 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [58117 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [58117 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [58118 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [62737 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [62737 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [62739 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [63444 ms] **A health reading was read from the BMC** (dbus): memory/free = 850931712.0
- [63444 ms] **Read a health reading from the BMC** (orchestrator): passed
- [63444 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
