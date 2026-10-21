# Run 20261021T043746-three-lane-failover — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [159 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [159 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57563 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [63515 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [63517 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [63847 ms] **BMC asks the accelerator on serial-a** (wire): 3-byte MCTP control message
- [63848 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [63862 ms] **BMC asks the accelerator on serial-a** (wire): 5-byte MCTP control message
- [64721 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [66073 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [66073 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [66074 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [69022 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [85996 ms] **Attach an emulated accelerator to the BMC** (orchestrator): RuntimeError: no discovery traffic seen on lane i2c via mctpi2c9: mctpd could not set up the endpoint (see ssh.jsonl)
