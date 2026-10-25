# Run 20261025T060144-e18c-default-wrongkey — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [120 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [120 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50641 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [64072 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [64081 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [64867 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [65021 ms] **Offering a wrongkey package (signed with the public 'insecure' upstream key and carrying its public half)** (orchestrator): 81920 bytes, staged only (OnReset), never applied
- [66012 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 2, "EventTimestamp": "2026-10-25T06:02:49+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 2, "Name": "Event Log" }
- [66531 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-25T06:02:49+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [66599 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [74710 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-25T06:02:56+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [74721 ms] **The log entry now exists** (dbus): entry 2
- [75441 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [75455 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [75539 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75562 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [75579 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75599 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [77885 ms] **The BMC answered a Redfish request** (redfish): HTTP 500 for /redfish/v1/UpdateService/FirmwareInventory/de07db30
- [83545 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [85435 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [85831 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/039d44e1
- [87725 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [88083 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/039d44e1
- [92816 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [93131 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/039d44e1
- [100521 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [100799 ms] **The update manager ABORTED while handling this package (and was restarted)** (orchestrator): glibc: corrupted size vs. prev_size; SIGABRT
- [100800 ms] **The BMC ACCEPTED the wrongkey package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated')
- [100800 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
