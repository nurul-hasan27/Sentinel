# Run 20261027T222831-e34c-bmc-good-image-kept — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [125 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): step 1 started
- [154 ms] **The BMC is switched on from image A (untouched)** (orchestrator): p07a-damaged-e-kept.static.mtd
- [96715 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [97831 ms] **The BMC answers again from image A** (orchestrator): 97.7 s from power-on
- [97832 ms] **Start the BMC from a damaged image and let the bench's watchdog fall back to the good one** (orchestrator): passed
- [97836 ms] **Ask the BMC a question over its web interface** (orchestrator): step 2 started
- [98248 ms] **The log entry now exists** (dbus): entry 2
- [98286 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-27T22:30:09+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [98875 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1
- [98875 ms] **Ask the BMC a question over its web interface** (orchestrator): passed
- [99251 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [99251 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [99252 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
