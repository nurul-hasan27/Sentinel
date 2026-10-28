# Run 20261027T164444-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [428 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [428 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [483 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [647 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [182917 ms] **BMC 2 answers on Redfish** (ssh): 182 s after the wait began
- [183245 ms] **BMC 1 answers on Redfish** (ssh): 182 s after the wait began
- [192914 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [196317 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [196414 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 9.4 s; copy 5 of 5 lines
- [196415 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [196415 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [196424 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [201215 ms] **BMC 1 answered the leak report in 3.61 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [201284 ms] **The partner's copy of the ledger has the leak hold after 0.1 s** (orchestrator): copied
- [201285 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [201285 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [201288 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [201289 ms] **BMC 1: kill** (orchestrator): kill
- [201290 ms] **BMC 1 killed** (ssh): process ended
- [201290 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [201298 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [219850 ms] **BMC 2 warned after 7.1 s and is in charge after 18.6 s** (orchestrator): takeover 18.6 s after BMC 1 stopped
- [234601 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [234603 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [234604 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [234613 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [237605 ms] **BMC 2 answered the leak report in 2.59 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [237606 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
