# Run 20261025T122728-e18b-default-unsigned — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [132 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [133 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [49234 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [54035 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [54043 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [55131 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [55317 ms] **Offering a unsigned package (no signature files at all)** (orchestrator): 71680 bytes, staged only (OnReset), never applied
- [62089 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 2, "EventTimestamp": "2026-10-25T12:28:28+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 2, "Name": "Event Log" }
- [63433 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [63667 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [63973 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-25T12:28:30+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [72280 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-25T12:28:37+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [72281 ms] **The log entry now exists** (dbus): entry 2
- [73026 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [73026 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [73097 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [73140 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [73155 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [73167 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [76096 ms] **The BMC answered a Redfish request** (redfish): HTTP 500 for /redfish/v1/UpdateService/FirmwareInventory/4c0e4d17
- [82018 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [83844 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [84219 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/039d44e1
- [86114 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [86580 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/039d44e1
- [94487 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [94881 ms] **The update manager ABORTED while handling this package (and was restarted)** (orchestrator): glibc: corrupted size vs. prev_size; SIGABRT
- [94881 ms] **The BMC ACCEPTED the unsigned package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated')
- [94881 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
