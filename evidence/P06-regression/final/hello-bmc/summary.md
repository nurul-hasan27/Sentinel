# Run 20261021T162224-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [103 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [104 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [48903 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54284 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54284 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [54286 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [55375 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [55375 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [55376 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [55647 ms] **A health reading was read from the BMC** (dbus): memory/free = 859779072.0
- [55647 ms] **Read a health reading from the BMC** (orchestrator): passed
- [55647 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
