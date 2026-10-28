# Run 20261027T210134-e18b-default-unsigned — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [65736 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [66543 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [66551 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [66921 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [67054 ms] **Offering a unsigned package (no signature files at all)** (orchestrator): 71680 bytes, staged only (OnReset), never applied
- [67961 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 2, "EventTimestamp": "2026-10-27T21:02:41+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 2, "Name": "Event Log" }
- [68482 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-27T21:02:42+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [68702 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [68882 ms] **The log entry now exists** (dbus): entry 2
- [69006 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-27T21:02:42+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [69103 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/dc61243d
- [69686 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [69693 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [69757 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69780 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [69818 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [69832 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [74557 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [74729 ms] **The BMC ACCEPTED the unsigned package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated'); firmware entry dc61243d appeared
- [74730 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
