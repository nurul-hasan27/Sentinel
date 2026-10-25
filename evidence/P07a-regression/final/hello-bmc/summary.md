# Run 20261025T023339-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [133 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [60208 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [77848 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [77850 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [77855 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [78733 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [79429 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [79430 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [79433 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [79972 ms] **A health reading was read from the BMC** (dbus): memory/free = 839974912.0
- [79972 ms] **Read a health reading from the BMC** (orchestrator): passed
- [79972 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
