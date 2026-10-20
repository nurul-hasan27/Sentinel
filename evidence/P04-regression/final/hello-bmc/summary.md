# Run 20261020T220111-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [122 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [123 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [570 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3790 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11439 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [32606 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [33210 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [43477 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [43478 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [47152 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [49114 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [53558 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [68583 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [68584 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [68587 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [68801 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [68801 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [68802 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [68868 ms] **A health reading was read from the BMC** (dbus): memory/free = 878284800.0
- [68868 ms] **Read a health reading from the BMC** (orchestrator): passed
- [68868 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
