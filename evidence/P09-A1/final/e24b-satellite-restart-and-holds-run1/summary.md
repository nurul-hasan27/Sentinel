# Run 20261101T043952-e24b-satellite-restart-and-holds — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [158 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [158 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [66212 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [68222 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-11-01T04:40:56+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [76714 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [76716 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 2 started
- [76719 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [76775 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [171752 ms] **BMC 1 answers on Redfish** (ssh): 94 s after the wait began
- [181035 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.0
- [182678 ms] **The main BMC lists satellite 1 under the prefix WdhCAILQ** (orchestrator): source WdhCAILQ
- [182679 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [182686 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 3 started
- [183561 ms] **The main BMC's manager list has 2 entries** (orchestrator): WdhCAILQ_bmc, bmc
- [185228 ms] **Satellite 1 through the main BMC: answer 200 in 1231 ms, identical to its own answer** (orchestrator): 200
- [185228 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
- [185229 ms] **Presenter pause** (orchestrator): Water is reported to the satellite. It sets its own hold. Can the main BMC show it?
- [185232 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): step 5 started
- [186891 ms] **Through the main BMC: the satellite's log shows 1 'LeakDetectedCritical' entry after 1.0 s** (orchestrator): the satellite itself shows 1; its open holds: leak-critical
- [186891 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): passed
- [186891 ms] **Presenter pause** (orchestrator): The satellite is switched off completely, then switched on again and registered again.
- [186893 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 7 started
- [186893 ms] **BMC 1: kill** (orchestrator): kill
- [187004 ms] **BMC 1 killed** (ssh): process ended
- [187004 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [187010 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 8 started
- [187011 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [187077 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [288892 ms] **BMC 1 answers on Redfish** (ssh): 101 s after the wait began
- [291802 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.1
- [296506 ms] **The main BMC lists satellite 1 under the prefix eyEy2mXz** (orchestrator): source eyEy2mXz
- [296507 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [296516 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 9 started
- [297233 ms] **The main BMC's manager list has 2 entries** (orchestrator): bmc, eyEy2mXz_bmc
- [298752 ms] **Satellite 1 through the main BMC: answer 200 in 1052 ms, identical to its own answer** (orchestrator): 200
- [298752 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
