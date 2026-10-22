# Run 20261021T155325-e15-route-sweep — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [209 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [209 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [45367 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [62078 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-21T15:54:23+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [62271 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [62272 ms] **Presenter pause** (orchestrator): The BMC is up. Now we compare what its web server promises with what it actually does.
- [62280 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): step 3 started
- [62402 ms] **Read the web server's own list of who may open which page** (orchestrator): 323 routes, 322 route/method pairs, 1544 privilege symbols
- [62792 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [62808 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [62850 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [62903 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [62920 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [62943 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [276913 ms] **Tried the pages as Anonymous** (redfish): 308 refused as expected, 4 allowed as expected, 0 surprises
- [276916 ms] **Tried the pages as ReadOnly** (redfish): 59 refused as expected, 209 allowed as expected, 1 surprises
- [276916 ms] **Tried the pages as Operator** (redfish): 41 refused as expected, 209 allowed as expected, 1 surprises
- [276916 ms] **Tried the pages as Administrator** (redfish): 0 refused as expected, 224 allowed as expected, 0 surprises
- [276916 ms] **Explained difference: ReadOnly GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [276917 ms] **Explained difference: Operator GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [276917 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): passed
