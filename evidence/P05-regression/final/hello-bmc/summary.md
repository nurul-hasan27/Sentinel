# Run 20261021T040202-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [133 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [134 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50912 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56636 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56636 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [56638 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [57299 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [57299 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [57300 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [57651 ms] **A health reading was read from the BMC** (dbus): memory/free = 862281728.0
- [57651 ms] **Read a health reading from the BMC** (orchestrator): passed
- [57651 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
