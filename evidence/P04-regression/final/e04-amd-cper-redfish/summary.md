# Run 20261020T222526-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [180 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [181 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [440 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3877 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [13384 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [40729 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [41740 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [54686 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [54889 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [63505 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [65606 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [81816 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [81819 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [89652 ms] **BMC asks the accelerator on serial-a** (wire): 3-byte MCTP control message
- [89653 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [89833 ms] **BMC asks the accelerator on serial-a** (wire): 5-byte MCTP control message
- [90035 ms] **The BMC set up the device's endpoint on serial-a by itself** (emulator): EID 9
- [90409 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [90538 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = set up by the BMC itself (sentinel-mctp-auto), EID 9)
- [91022 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [91022 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [91032 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [92301 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [92303 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [92306 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [92413 ms] **A log entry is created for the report** (dbus): severity class Fatal
- [92451 ms] **The BMC confirmed the error report on serial-a** (wire): PLDM completion code 0x00
- [92451 ms] **Make the accelerator report an error** (orchestrator): passed
- [92453 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [92477 ms] **The log entry now exists** (dbus): entry 2
- [92486 ms] **The original report bytes are fetched** (dbus): entry 2
- [92773 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [92818 ms] **The CPER processor received the report** (journal): 472 bytes from /xyz/openbmc_project/inventory/system/board/Terminus_32
- [92930 ms] **The original report bytes are fetched** (dbus): entry 2
- [92941 ms] **Redfish shows the decoded report** (redfish): 12 AMD fields compared, all equal; original bytes identical
- [92942 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
