# Run 20261027T180620-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [212 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [212 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [241 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [325 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [111634 ms] **BMC 2 answers on Redfish** (ssh): 111 s after the wait began
- [112494 ms] **BMC 1 answers on Redfish** (ssh): 112 s after the wait began
- [133991 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [136487 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [136528 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 14.3 s; copy 5 of 5 lines
- [136528 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [136528 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [136531 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [137800 ms] **BMC 1 answered the leak report in 1.08 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [137839 ms] **The partner's copy of the ledger has the leak hold after 0.0 s** (orchestrator): copied
- [137839 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [137840 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [137841 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [137841 ms] **BMC 1: pause** (orchestrator): pause
- [137843 ms] **BMC 1 paused** (ssh): answers nothing
- [137843 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [137847 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [157145 ms] **BMC 2 warned after 6.7 s and is in charge after 19.3 s** (orchestrator): takeover 19.3 s after BMC 1 stopped
- [159339 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [159340 ms] **BMC 1 continues** (ssh): running again
- [162001 ms] **The old BMC 1 stepped down 2.7 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [162001 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [162001 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [162004 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [163267 ms] **BMC 2 answered the leak report in 0.98 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [163267 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
