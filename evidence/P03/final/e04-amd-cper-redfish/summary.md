# Run 20261020T113324-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [168 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [168 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [424 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3845 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11725 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [34295 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [35100 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [43977 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [47805 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [49422 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [50342 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [52454 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [52460 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [53853 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [65309 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [65484 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [65654 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [65693 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [65693 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [65850 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [66753 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [66754 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [66758 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [68203 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [68208 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [68213 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [68327 ms] **Make the accelerator report an error** (orchestrator): passed
- [68329 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [68683 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [68879 ms] **Redfish shows the decoded report** (ssh): 8 AMD fields compared, all equal; original bytes identical
- [68879 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
