# Run 20261021T161802-e18b-default-unsigned — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [114 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [114 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54730 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [74443 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [74453 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [74678 ms] **The log entry now exists** (dbus): entry 2
- [74887 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-21T16:19:11+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [74939 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [75019 ms] **Offering a unsigned package (no signature files at all)** (orchestrator): 71680 bytes, staged only (OnReset), never applied
- [75538 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [75607 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [75663 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75710 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [75759 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [75759 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [75960 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-21T16:19:12+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [76469 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 4, "EventTimestamp": "2026-10-21T16:19:19+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 4, "Name": "Event Log" }
- [76496 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [76860 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/95d76fca
- [82276 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [82443 ms] **The BMC ACCEPTED the unsigned package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated'); firmware entry 95d76fca appeared
- [82444 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
