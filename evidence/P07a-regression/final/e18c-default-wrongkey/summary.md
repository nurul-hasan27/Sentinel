# Run 20261025T040822-e18c-default-wrongkey — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [135 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [135 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [51768 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56016 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56025 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [58561 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [58770 ms] **Offering a wrongkey package (signed with the public 'insecure' upstream key and carrying its public half)** (orchestrator): 81920 bytes, staged only (OnReset), never applied
- [60584 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 2, "EventTimestamp": "2026-10-25T04:09:19+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 2, "Name": "Event Log" }
- [61154 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-25T04:09:20+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [61198 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [61753 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/f413621b
- [69238 ms] **The log entry now exists** (dbus): entry 2
- [69293 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-25T04:09:27+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [69299 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [69561 ms] **The BMC ACCEPTED the wrongkey package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated'); firmware entry f413621b appeared
- [69561 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
