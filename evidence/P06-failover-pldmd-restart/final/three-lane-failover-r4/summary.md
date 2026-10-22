# Run 20261021T201616-three-lane-failover — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [151 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [151 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [56854 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [77300 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [77305 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [79585 ms] **The log entry now exists** (dbus): entry 2
- [79599 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-21T20:17:35+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [81791 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [81796 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [81885 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [81902 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [81932 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [81933 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [82640 ms] **BMC asks the accelerator on i2c** (wire): 4-byte MCTP control message
- [82641 ms] **Accelerator answers the BMC on i2c** (wire): 7-byte MCTP control message
- [82664 ms] **BMC asks the accelerator on i2c** (wire): 6-byte MCTP control message
- [82717 ms] **The BMC set up the accelerator's endpoint on mctpi2c9** (ssh): EID 9
- [82963 ms] **The BMC set up the accelerator's endpoint on mctpusb0** (ssh): EID 10
- [83019 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [83057 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [83057 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [83057 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [83080 ms] **The BMC found the accelerator** (journal): EID 10 discovered
- [83345 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [83355 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [83371 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [87852 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [87852 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [87875 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [87875 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [87894 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [87895 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [87900 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [87900 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [87905 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [95818 ms] **Attach an emulated accelerator to the BMC** (orchestrator): RuntimeError: no discovery traffic seen on lane(s) ['serial-a']; mctpd could not set up the endpoint (see ssh.jsonl)
