# Run 20261022T025936-e04-amd-cper-redfish — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [118 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [118 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [58789 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [74029 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T03:00:44+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [83351 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [83359 ms] **Attach an emulated accelerator to the BMC** (orchestrator): step 2 started
- [85862 ms] **BMC asks the accelerator on serial-a** (wire): 3-byte MCTP control message
- [85865 ms] **Accelerator answers the BMC on serial-a** (wire): 7-byte MCTP control message
- [85893 ms] **BMC asks the accelerator on serial-a** (wire): 5-byte MCTP control message
- [86219 ms] **The BMC set up the device's endpoint on serial-a by itself** (emulator): EID 9
- [86721 ms] **Accelerator attached** (orchestrator): lanes: serial-a (serial-a = set up by the BMC itself (sentinel-mctp-auto), EID 9)
- [86746 ms] **The BMC found the accelerator** (journal): EID 9 discovered
- [87346 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 81 supported
- [87346 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 80 supported
- [87361 ms] **The BMC learned what the accelerator can do** (journal): type 2 cmd 4 supported
- [88736 ms] **Attach an emulated accelerator to the BMC** (orchestrator): passed
- [88738 ms] **Make the accelerator report an error** (orchestrator): step 3 started
- [88739 ms] **Error report #1 sent on serial-a** (wire): fatal · AMD GPU non-standard error · 473 bytes
- [88889 ms] **A log entry is created for the report** (dbus): severity class Fatal
- [88914 ms] **The BMC confirmed the error report on serial-a** (wire): PLDM completion code 0x00
- [88915 ms] **Make the accelerator report an error** (orchestrator): passed
- [88916 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): step 4 started
- [88985 ms] **The log entry now exists** (dbus): entry 3
- [89017 ms] **The original report bytes are fetched** (dbus): entry 3
- [89099 ms] **The CPER processor received the report** (journal): 472 bytes from /xyz/openbmc_project/inventory/system/board/Terminus_32
- [89295 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-22T03:01:03+00:00", "Message": "The health of resource `Sentinel verdict fatal-gpu-memory` has changed to Critical.", "MessageArgs": [ "Sentinel verdict fatal-gpu-memory", "Critical" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedCritical", "Severity": "Critical" } ], "Id": "4", "Name": "Event Log" }
- [89498 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems/system/LogServices/EventLog/Entries
- [89716 ms] **The original report bytes are fetched** (dbus): entry 3
- [89727 ms] **Redfish shows the decoded report** (redfish): 12 AMD fields compared, all equal; original bytes identical
- [89728 ms] **Check the error report shows up in Redfish, decoded, with the original kept** (orchestrator): passed
- [89729 ms] **Wait for the BMC's live announcement of an event** (orchestrator): step 5 started
- [89729 ms] **Wait for the BMC's live announcement of an event** (orchestrator): passed
