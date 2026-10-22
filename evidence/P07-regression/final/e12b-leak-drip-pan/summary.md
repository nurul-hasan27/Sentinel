# Run 20261022T034212-e12b-leak-drip-pan — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [116 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [116 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [57792 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [65480 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [65481 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [65520 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [65520 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [65521 ms] **Make a leak sensor trip** (orchestrator): step 3 started
- [76638 ms] **The log entry now exists** (dbus): entry 2
- [76680 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-22T03:43:22+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [77557 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [77571 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [77576 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [77608 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [77628 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [77636 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [86704 ms] **Sensor line gpioV6 driven active** (qmp): gpioV6 = 1
- [86704 ms] **Make a leak sensor trip** (orchestrator): passed
- [86707 ms] **Check how the system answered the leak or pump problem** (orchestrator): step 4 started
- [86729 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.State.Leak.Detector", {"State": {"type": "s", "data": "xyz.openbmc_project.State.Leak.Detector.Detector
- [86773 ms] **The log entry now exists** (dbus): entry 3
- [87065 ms] **The BMC's leak detector noticed a leak** (journal): Warning leak: /xyz/openbmc_project/state/leak/detector/drip_pan
- [87489 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-22T03:43:38+00:00", "Message": "Leak detector 'drip_pan' reports a warning level leak.", "MessageArgs": [ "drip_pan" ], "MessageId": "Environmental.1.1.LeakDetectedWarning", "Severity": "Warning" }, { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-22T03:43:38+00:00", "Message": "The health of resource `Sentinel facility response leak-warning (drip_pan)` has changed to Warning.", "MessageArgs": [ "Sentinel facility response leak-warning (drip_pan)", "Warning" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedWarning", "Severity": "Warning" } ], "Id": "5", "Name": "Event Log" }
- [88796 ms] **The Coordinator received a facility report** (ssh): leak drip_pan warning asserted
- [88796 ms] **Coordinator graded it 1: inspect** (ssh): Leak detector 'drip_pan' reports moisture in a low-risk place (warning). Recorded; have someone inspect. No valve or power action is taken.
- [88796 ms] **Cooling unit says its valve is open (simulator)** (emulator): valve 100 % open
- [89124 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Chassis
- [90530 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Chassis/Sentinel_Rack_Leak_Detectors/ThermalSubsystem/LeakDetection/LeakDetectors/drip_pan
- [90530 ms] **Check how the system answered the leak or pump problem** (orchestrator): passed
- [90533 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 5 started
- [110708 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [110724 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [110847 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [110853 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 6 started
- [111180 ms] **Ledger verified** (ssh): LEDGER OK: 9 entries, 1 signed checkpoint(s) verified, root 062f3a91a5022eb0…
- [111180 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
