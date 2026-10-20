# Run 20261020T152625-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [109 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [110 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [358 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3779 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11629 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [32959 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [33763 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [42621 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [42622 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [46850 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [47557 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [48335 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [48336 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [48826 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [53691 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [60156 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [60329 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [60336 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [60369 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [60369 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [60832 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [60839 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [60839 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [61231 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [62377 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [62381 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [62385 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [62480 ms] **Make the accelerator report an error** (orchestrator): passed
- [62482 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [62802 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [62932 ms] **Redfish shows the decoded report** (redfish): 12 AMD fields compared, all equal; original bytes identical
- [62933 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
