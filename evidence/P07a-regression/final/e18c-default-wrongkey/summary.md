# Run 20261025T122908-e18c-default-wrongkey — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [121 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [121 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [50206 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [56074 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [56083 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): step 2 started
- [56893 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [57316 ms] **Offering a wrongkey package (signed with the public 'insecure' upstream key and carrying its public half)** (orchestrator): 81920 bytes, staged only (OnReset), never applied
- [63684 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/host0 ["xyz.openbmc_project.Control.Boot.RebootAttempts", {"AttemptsLeft": {"type": "u", "data": 3}}, []]
- [64269 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 2, "EventTimestamp": "2026-10-25T12:30:11+00:00", "MemberId": "0", "Message": "The task with Id '0' has started.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskStarted", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 2, "Name": "Event Log" }
- [64990 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "@odata.type": "#Message.v1_1_1.Message", "EventId": 3, "EventTimestamp": "2026-10-25T12:30:11+00:00", "MemberId": "0", "Message": "The task with Id '0' has completed.", "MessageArgs": [ "0" ], "MessageId": "TaskEvent.1.0.TaskCompletedOK", "MessageSeverity": "OK", "OriginOfCondition": "/redfish/v1/TaskService/Tasks/0", "Resolution": "None." } ], "Id": 3, "Name": "Event Log" }
- [65113 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory
- [65548 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/UpdateService/FirmwareInventory/56cdc542
- [72580 ms] **The log entry now exists** (dbus): entry 2
- [74171 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-25T12:30:17+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "5", "Name": "Event Log" }
- [74176 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [74419 ms] **The update manager ABORTED while handling this package (and was restarted)** (orchestrator): glibc: corrupted size vs. prev_size; SIGABRT
- [74420 ms] **The BMC ACCEPTED the wrongkey package** (orchestrator): the image was staged ('BMC image ready; need reboot to get activated'); firmware entry 56cdc542 appeared
- [74420 ms] **Offer the BMC a damaged or untrustworthy firmware package** (orchestrator): passed
