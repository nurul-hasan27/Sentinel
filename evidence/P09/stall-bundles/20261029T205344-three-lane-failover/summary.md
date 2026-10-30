# Run 20261029T205344-three-lane-failover — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [166 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [167 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [95221 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [96669 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [96674 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [96692 ms] **Warning: this computer is busy** (emulator): load 0.82 per core
- [96973 ms] **The log entry now exists** (dbus): entry 2
- [96991 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-29T20:55:21+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [96993 ms] **BMC asks the accelerator on serial-a** (wire): 3-byte MCTP control message
- [96994 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [97027 ms] **BMC asks the accelerator on serial-a** (wire): 5-byte MCTP control message
- [97791 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [98284 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [98331 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [98367 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [98433 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [98434 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [98463 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [98518 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [98519 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [98533 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [114840 ms] **The BMC set up the accelerator's endpoint on mctpi2c9** (ssh): EID 9
- [115137 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [137996 ms] **Lane i2c stalled: facts taken from the BMC's side (2 frames seen)** (ssh): kept in ssh.jsonl
- [138002 ms] **Attach an emulated accelerator to the BMC** (orchestrator): RuntimeError: lane i2c via mctpi2c9: the BMC did not finish discovering the device (only 2 frames seen; see ssh.jsonl)
