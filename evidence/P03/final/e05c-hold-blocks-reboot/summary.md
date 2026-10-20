# Run 20261020T170409-e05c-hold-blocks-reboot — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [399 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [400 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [850 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [4071 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11926 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [32056 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [32661 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [40714 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [40714 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [46172 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [47100 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [50600 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [59121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [59125 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [63092 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [63267 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [63272 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [63310 ms] **The BMC set up the accelerator's endpoint on mctpserial0** (ssh): EID 9
- [63310 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = mctpserial0, EID 9)
- [63637 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [64242 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [64242 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [64248 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [65319 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [65325 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [65329 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [65434 ms] **Make the accelerator report an error** (orchestrator): passed
- [65437 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 4 started
- [65528 ms] **Coordinator verdict: drain** (ssh): The accelerator reported a fatal hardware error that could not be repaired (AMD GPU error record; the exact failing part is not identified by this rule). Move work off this server (drain it) and have the accelerator checked. Firmware activation and host power cycling are on hold until someone acknowledges.
- [65594 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): got None, wanted 'drain-recommended'
