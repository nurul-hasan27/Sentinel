# Run 20261020T115059-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [370 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [371 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [825 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [4045 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [12099 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [33857 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [34664 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [43923 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [43923 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [46825 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [49558 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [53585 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [64318 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64325 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [68621 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68802 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68808 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68850 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [68850 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [69306 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [69319 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [69319 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [69323 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [70857 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [70860 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [70864 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [71004 ms] **Make the accelerator report an error** (orchestrator): passed
- [71006 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [71389 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [71554 ms] **Redfish shows the decoded report** (redfish): 10 AMD fields compared, all equal; original bytes identical
- [71554 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
