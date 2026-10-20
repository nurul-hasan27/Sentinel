# Run 20261020T122305-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [565 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3784 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11034 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [30766 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [31575 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [39827 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [40029 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [43460 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [44860 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [45400 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [45401 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [45401 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [47820 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [47820 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [47821 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [48954 ms] **A health reading was read from the BMC** (dbus): memory/free = 884584448.0
- [48954 ms] **Read a health reading from the BMC** (orchestrator): passed
- [48954 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
