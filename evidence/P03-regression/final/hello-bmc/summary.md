# Run 20261020T153648-hello-bmc — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [105 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [105 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [353 ms] **Boot loader starts** (emulator): U-Boot SPL 2019.04 (Sep 29 2026 - 13:08:55 +0000)
- [3787 ms] **Linux kernel starts** (emulator): Starting kernel ...
- [11663 ms] **OpenBMC userspace starts** (emulator): Welcome to Phosphor OpenBMC (Phosphor OpenBMC Project Reference Distro) None!
- [34507 ms] **Management service starts** (emulator): [  OK  ] Started bmcweb server.
- [35316 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor certificate manager for bmcweb.
- [45023 ms] **Management service starts** (emulator): [  OK  ] Started Phosphor Software Manager.
- [45225 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor Chassis0 State Manager.
- [50280 ms] **State manager is running** (emulator): [  OK  ] Started Phosphor BMC State Manager.
- [50532 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [55130 ms] **Login prompt reached** (emulator): evb-ast2600 login:
- [61805 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [61805 ms] **Presenter pause** (orchestrator): The BMC is up. Its boot messages above came straight from its own console. Now we ask it a question.
- [61806 ms] **Ask the BMC a question over its web interface** (orchestrator): step 3 started
- [62023 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [62023 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [62024 ms] **Read a health reading from the BMC** (orchestrator): step 4 started
- [62086 ms] **A health reading was read from the BMC** (dbus): memory/free = 882720768.0
- [62087 ms] **Read a health reading from the BMC** (orchestrator): passed
- [62087 ms] **Presenter pause** (orchestrator): That number came from the BMC's own internal message bus, not from us.
