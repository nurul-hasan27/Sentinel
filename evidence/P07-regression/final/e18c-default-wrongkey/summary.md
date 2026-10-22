# Run 20261022T024726-e18c-default-wrongkey — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [108 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [108 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [54080 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [80091 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T02:48:46+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [81125 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [81137 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [81677 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [81915 ms] **Offering a wrongkey package (signed with the public 'insecure' upstream key and carrying its public half)** (orchestrator): 81920 bytes, staged only (OnReset), never applied
- [82789 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-22T02:48:48+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [83335 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 4, "EventTimestamp": "2026-10-22T02:48:49+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 4, "Name": "Event Log" }
- [83369 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [83733 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/eef6440b
- [89212 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [89378 ms] **The BMC ACCEPTED the wrongkey package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated'); firmware entry eef6440b appeared
- [89378 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
