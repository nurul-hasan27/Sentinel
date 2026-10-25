# Run 20261025T023505-reboot-check — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [158 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [158 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [63621 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68371 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68379 ms] **Restart the BMC** (orchestrator): step 2 started
- [68379 ms] **Restarting the BMC (hard)** (orchestrator): reboot requested
- [127729 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [132770 ms] **Restart the BMC** (orchestrator): passed
- [132772 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [134096 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [134097 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [134098 ms] **Restart the BMC** (orchestrator): step 4 started
- [134099 ms] **Restarting the BMC (graceful)** (orchestrator): reboot requested
- [225506 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [229001 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [234622 ms] **Restart the BMC** (orchestrator): passed
- [234624 ms] **Ask the BMC a question over its web interface** (orchestrator): step 5 started
- [235955 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [235956 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [236391 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
