# Run 20261030T014613-e12b-leak-drip-pan — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [123 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [124 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [74838 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [75573 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [75575 ms] **Attach the pretend cooling unit** (orchestrator): step 2 started
- [75610 ms] **Pretend cooling unit attached (simulator)** (orchestrator): 2 pumps, valve 100 % open, health OK
- [75611 ms] **Attach the pretend cooling unit** (orchestrator): passed
- [75611 ms] **Make a leak sensor trip** (orchestrator): step 3 started
- [77406 ms] **The log entry now exists** (dbus): entry 2
- [77463 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-30T01:47:30+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [78168 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [78209 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [78261 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [78290 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [78326 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [78333 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [104396 ms] **Sensor line gpioV6 driven active** (qmp): gpioV6 = 1
- [104396 ms] **Make a leak sensor trip** (orchestrator): passed
- [104398 ms] **Check how the system answered the leak or pump problem** (orchestrator): step 4 started
- [104419 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.State.Leak.Detector", {"State": {"type": "s", "data": "xyz.openbmc_project.State.Leak.Detector.Detector
- [104448 ms] **The log entry now exists** (dbus): entry 3
- [104746 ms] **The BMC's leak detector noticed a leak** (journal): Warning leak: /xyz/openbmc_project/state/leak/detector/drip_pan
- [105077 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "3", "EventTimestamp": "2026-10-30T01:47:53+00:00", "Message": "Leak detector 'drip_pan' reports a warning level leak.", "MessageArgs": [ "drip_pan" ], "MessageId": "Environmental.1.1.LeakDetectedWarning", "Severity": "Warning" }, { "Context": "", "EventId": "4", "EventTimestamp": "2026-10-30T01:47:53+00:00", "Message": "The health of resource `Sentinel facility response leak-warning (drip_pan)` has changed to Warning.", "MessageArgs": [ "Sentinel facility response leak-warning (drip_pan)", "Warning" ], "MessageId": "ResourceEvent.1.3.ResourceStatusChangedWarning", "Severity": "Warning" } ], "Id": "5", "Name": "Event Log" }
- [106539 ms] **The Coordinator received a facility report** (ssh): leak drip_pan warning asserted
- [106539 ms] **Coordinator graded it 1: inspect** (ssh): Leak detector 'drip_pan' reports moisture in a low-risk place (warning). Recorded; have someone inspect. No valve or power action is taken.
- [106540 ms] **Cooling unit says its valve is open (simulator)** (emulator): valve 100 % open
- [106915 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Chassis
- [107184 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Chassis/Sentinel_Rack_Leak_Detectors/ThermalSubsystem/LeakDetection/LeakDetectors/drip_pan
- [107184 ms] **Check how the system answered the leak or pump problem** (orchestrator): passed
- [107187 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): step 5 started
- [127612 ms] **Someone asked the Safety Coordinator for a decision** (dbus): action firmware.activate
- [127637 ms] **Coordinator: firmware.activate is ALLOW** (ssh): No rule objects to this action.
- [127744 ms] **Ask the Safety Coordinator what it concluded or decided** (orchestrator): passed
- [127749 ms] **Check the evidence ledger has not been tampered with** (orchestrator): step 6 started
- [128072 ms] **Ledger verified** (ssh): LEDGER OK: 10 entries, 1 signed checkpoint(s) verified, root d249afb5fee2076c…
- [128072 ms] **Check the evidence ledger has not been tampered with** (orchestrator): passed
