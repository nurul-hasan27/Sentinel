# Run 20261020T171420-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [144 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [144 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [591 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3812 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11465 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [33812 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [34623 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [45138 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [45542 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [50977 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [52084 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [55805 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [64128 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64131 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [68187 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68202 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68205 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [68225 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [68225 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [68512 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [68533 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [68533 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [68537 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [70233 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [70236 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [70240 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [70374 ms] **A log entry is created for the report** (dbus): severity class Fatal
- [70384 ms] **Make the accelerator report an error** (orchestrator): passed
- [70387 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [70413 ms] **The log entry now exists** (dbus): entry 2
- [70427 ms] **The original report bytes are fetched** (dbus): entry 2
- [70706 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [70829 ms] **The original report bytes are fetched** (dbus): entry 2
- [70838 ms] **Redfish shows the decoded report** (redfish): 12 AMD fields compared, all equal; original bytes identical
- [70838 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
- [70994 ms] **The CPER processor received the report** (journal): 472 bytes from /xyz/openbmc_project/inventory/system/board/Terminus_32
