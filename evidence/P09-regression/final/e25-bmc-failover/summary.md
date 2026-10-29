# Run 20261029T201933-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [199 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [199 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [237 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [333 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [88976 ms] **BMC 1 answers on Redfish** (ssh): 88 s after the wait began
- [88993 ms] **BMC 2 answers on Redfish** (ssh): 88 s after the wait began
- [104001 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [113558 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [113590 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 11.9 s; copy 5 of 5 lines
- [113590 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [113590 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [113592 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [114470 ms] **BMC 1 answered the leak report in 0.67 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [115031 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [115031 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [115032 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [115033 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [115034 ms] **BMC 1: kill** (orchestrator): kill
- [115145 ms] **BMC 1 killed** (ssh): process ended
- [115146 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [115148 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [133209 ms] **BMC 2 warned after 5.7 s and is in charge after 18.1 s** (orchestrator): takeover 18.1 s after BMC 1 stopped
- [135515 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [135515 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [135515 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [135516 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [136285 ms] **BMC 2 answered the leak report in 0.58 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [136285 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
