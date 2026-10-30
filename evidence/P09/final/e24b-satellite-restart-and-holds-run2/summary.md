# Run 20261029T233533-e24b-satellite-restart-and-holds — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [157 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [158 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [69135 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [70879 ms] **The BMC pushed an event** (redfish): { "@odata.type": "#Event.v1_4_0.Event", "Events": [ { "Context": "", "EventId": "2", "EventTimestamp": "2026-10-29T23:36:39+00:00", "Message": "Unknown Board with serial number Unknown was installed.", "MessageArgs": [ "Unknown", "Board", "Unknown" ], "MessageId": "OpenBMC.0.5.InventoryAdded", "Severity": "OK" } ], "Id": "3", "Name": "Event Log" }
- [75546 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [75548 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 2 started
- [75551 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [75610 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [153025 ms] **BMC 1 answers on Redfish** (ssh): 77 s after the wait began
- [160445 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.0
- [162430 ms] **The main BMC lists satellite 1 under the prefix etJyJkDx** (orchestrator): source etJyJkDx
- [162431 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [162435 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 3 started
- [163096 ms] **The main BMC's manager list has 2 entries** (orchestrator): bmc, etJyJkDx_bmc
- [164613 ms] **Satellite 1 through the main BMC: answer 200 in 998 ms, identical to its own answer** (orchestrator): 200
- [164613 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
- [164613 ms] **Presenter pause** (orchestrator): Water is reported to the satellite. It sets its own hold. Can the main BMC show it?
- [164616 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): step 5 started
- [165904 ms] **Through the main BMC: the satellite's log shows 1 'LeakDetectedCritical' entry after 0.8 s** (orchestrator): the satellite itself shows 1; its open holds: leak-critical
- [165905 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): passed
- [165905 ms] **Presenter pause** (orchestrator): The satellite is switched off completely, then switched on again and registered again.
- [165906 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 7 started
- [165906 ms] **BMC 1: kill** (orchestrator): kill
- [166011 ms] **BMC 1 killed** (ssh): process ended
- [166011 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [166016 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 8 started
- [166016 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [166071 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [255891 ms] **BMC 1 answers on Redfish** (ssh): 89 s after the wait began
- [258771 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.1
- [263034 ms] **The main BMC lists satellite 1 under the prefix HDStOH5D** (orchestrator): source HDStOH5D
- [263034 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [263041 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 9 started
- [263656 ms] **The main BMC's manager list has 2 entries** (orchestrator): HDStOH5D_bmc, bmc
- [265055 ms] **Satellite 1 through the main BMC: answer 200 in 986 ms, identical to its own answer** (orchestrator): 200
- [265055 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
