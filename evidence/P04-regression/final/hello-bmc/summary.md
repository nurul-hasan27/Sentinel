# Run 20261020T210813-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [201 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [202 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [661 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3881 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11552 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [33999 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [35007 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [45489 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [45694 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [51774 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [54189 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [55613 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [57695 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [57696 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [57701 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [63534 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [63536 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [63537 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [66104 ms] **A health reading was read from the BMC** (dbus): memory/free = 877858816.0
- [66105 ms] **Read a health reading from the BMC** (orchestrator): passed
- [66105 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
