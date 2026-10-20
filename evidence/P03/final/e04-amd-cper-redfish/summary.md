# Run 20261020T120039-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [171 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [172 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [623 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [4046 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [12522 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [34942 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [35948 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [46337 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [46741 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [48030 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [57652 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [66799 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66805 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [70831 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [70842 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [70847 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [71054 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [71054 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [71321 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [71710 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [71711 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [71718 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [73063 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [73069 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [73074 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [73191 ms] **Make the accelerator report an error** (orchestrator): passed
- [73193 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [73550 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [73675 ms] **Redfish shows the decoded report** (redfish): 12 AMD fields compared, all equal; original bytes identical
- [73675 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
