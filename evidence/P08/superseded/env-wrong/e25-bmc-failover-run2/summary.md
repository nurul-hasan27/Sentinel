# Run 20261027T164055-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [306 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [306 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [350 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [522 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [134467 ms] **BMC 2 answers on Redfish** (ssh): 133 s after the wait began
- [167203 ms] **BMC 1 answers on Redfish** (ssh): 166 s after the wait began
- [172489 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [187765 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [190767 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 21.4 s; copy 5 of 5 lines
- [190768 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [190769 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [190775 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [199456 ms] **BMC 1 answered the leak report in 8.2 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [201825 ms] **The partner's copy of the ledger has the leak hold after 2.4 s** (orchestrator): copied
- [201827 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [201828 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [201833 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [201833 ms] **BMC 1: kill** (orchestrator): kill
- [201835 ms] **BMC 1 killed** (ssh): process ended
- [201836 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [201845 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [220314 ms] **BMC 2 warned after 6.4 s and is in charge after 18.5 s** (orchestrator): takeover 18.5 s after BMC 1 stopped
- [222599 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [222599 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [222600 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [222602 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [223574 ms] **BMC 2 answered the leak report in 0.75 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [223574 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
