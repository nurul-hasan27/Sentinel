# Run 20261021T155803-e15b-route-sweep-hardened — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [111 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [111 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [53927 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [53936 ms] **Is the factory password forced to change at first login?** (orchestrator): step 2 started
- [54519 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/AccountService/Accounts/root
- [56150 ms] **The BMC answered a Redfish request** (redfish): HTTP 403 for /redfish/v1/Systems
- [56150 ms] **Factory password must be changed first** (orchestrator): PasswordChangeRequired=True; GET /redfish/v1/Systems -> HTTP 403 (Base.1.19.PasswordChangeRequired)
- [56521 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [61965 ms] **A new password was set for root** (redfish): HTTP 204
- [62390 ms] **The BMC answered a Redfish request** (redfish): HTTP 200 for /redfish/v1/Systems
- [63605 ms] **Is the factory password forced to change at first login?** (orchestrator): passed
- [63613 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): step 3 started
- [63743 ms] **Read the web server's own list of who may open which page** (orchestrator): 323 routes, 322 route/method pairs, 1544 privilege symbols
- [70878 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-21T15:59:09+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [70886 ms] **The log entry now exists** (dbus): entry 2
- [71708 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "/xyz
- [71740 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/tray/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/board
- [71781 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [71805 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/manifold/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [71852 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan ["xyz.openbmc_project.Association.Definitions", {"Associations": {"type": "a(sss)", "data": [["monitoring", "monitored_by", "
- [71869 ms] **A state value changed** (dbus): signal PropertiesChanged /xyz/openbmc_project/state/leak/detector/drip_pan/monitoring ["xyz.openbmc_project.Association", {"endpoints": {"type": "as", "data": ["/xyz/openbmc_project/inventory/system/b
- [299727 ms] **Tried the pages as Anonymous** (redfish): 308 refused as expected, 4 allowed as expected, 0 surprises
- [299730 ms] **Tried the pages as ReadOnly** (redfish): 59 refused as expected, 209 allowed as expected, 1 surprises
- [299731 ms] **Tried the pages as Operator** (redfish): 41 refused as expected, 209 allowed as expected, 1 surprises
- [299731 ms] **Tried the pages as Administrator** (redfish): 0 refused as expected, 224 allowed as expected, 0 surprises
- [299731 ms] **Explained difference: ReadOnly GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [299731 ms] **Explained difference: Operator GET /redfish/v1/AccountService/Accounts/<str>/** (redfish): expected allow, got 403
- [299731 ms] **Try every web page as a stranger, a read-only user, an operator and an admin** (orchestrator): passed
