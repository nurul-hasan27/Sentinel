# Run 20261022T024903-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [122 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [59807 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [64578 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64578 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [64582 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [68450 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [68450 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [68452 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [69327 ms] **A health reading was read from the BMC** (dbus): memory/free = 856182784.0
- [69327 ms] **Read a health reading from the BMC** (orchestrator): passed
- [69327 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
