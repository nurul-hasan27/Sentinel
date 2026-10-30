# Run 20261029T233120-e24b-satellite-restart-and-holds — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [243 ms] **Switch the BMC on and wait until it is ready** (orchestrator): step 1 started
- [244 ms] **Starting the emulated BMC** (orchestrator): QEMU launched
- [67720 ms] **Subscribed to the BMC's live event stream** (redfish): HTTP 200
- [73581 ms] **Switch the BMC on and wait until it is ready** (orchestrator): passed
- [73584 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 2 started
- [73587 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [73639 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [143760 ms] **BMC 1 answers on Redfish** (ssh): 70 s after the wait began
- [148558 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.0
- [151838 ms] **The main BMC lists satellite 1 under the prefix JiFwQ5zM** (orchestrator): source JiFwQ5zM
- [151839 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [151843 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 3 started
- [153086 ms] **The main BMC's manager list has 2 entries** (orchestrator): JiFwQ5zM_bmc, bmc
- [154618 ms] **Satellite 1 through the main BMC: answer 200 in 1084 ms, identical to its own answer** (orchestrator): 200
- [154618 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
- [154618 ms] **Presenter pause** (orchestrator): Water is reported to the satellite. It sets its own hold. Can the main BMC show it?
- [154621 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): step 5 started
- [156291 ms] **Through the main BMC: the satellite's log shows 1 'LeakDetectedCritical' entry after 1.0 s** (orchestrator): the satellite itself shows 1; its open holds: leak-critical
- [156292 ms] **Can the main BMC show what a satellite's leak response did?** (orchestrator): passed
- [156292 ms] **Presenter pause** (orchestrator): The satellite is switched off completely, then switched on again and registered again.
- [156293 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 7 started
- [156294 ms] **BMC 1: kill** (orchestrator): kill
- [156400 ms] **BMC 1 killed** (ssh): process ended
- [156400 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [156402 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): step 8 started
- [156402 ms] **Another emulated BMC (number 1) is switched on next to the main one** (orchestrator): ports ssh 2232, https 2453
- [156456 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [238570 ms] **BMC 1 answers on Redfish** (ssh): 82 s after the wait began
- [241032 ms] **The main BMC is told to trust satellite 1's certificate** (ssh): ac37a255.1
- [245356 ms] **The main BMC lists satellite 1 under the prefix DEBG5Nl4** (orchestrator): source DEBG5Nl4
- [245357 ms] **Start another emulated BMC and let the main BMC take it into its rack view** (orchestrator): passed
- [245361 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): step 9 started
- [246001 ms] **The main BMC's manager list has 2 entries** (orchestrator): DEBG5Nl4_bmc, bmc
- [247455 ms] **Satellite 1 through the main BMC: answer 200 in 974 ms, identical to its own answer** (orchestrator): 200
- [247455 ms] **Look at the whole rack through the main BMC and check it tells the truth** (orchestrator): passed
