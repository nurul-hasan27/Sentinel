# Run 20261027T180908-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [195 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [196 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [226 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [314 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [104446 ms] **BMC 2 answers on Redfish** (ssh): 104 s after the wait began
- [105397 ms] **BMC 1 answers on Redfish** (ssh): 105 s after the wait began
- [109950 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [122473 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [123414 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 16.7 s; copy 5 of 5 lines
- [123414 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [123414 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [123417 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [126456 ms] **BMC 1 answered the leak report in 2.73 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [126489 ms] **The partner's copy of the ledger has the leak hold after 0.0 s** (orchestrator): copied
- [126490 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [126490 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [126492 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [126492 ms] **BMC 1: pause** (orchestrator): pause
- [126494 ms] **BMC 1 paused** (ssh): answers nothing
- [126494 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [126498 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [145396 ms] **BMC 2 warned after 6.7 s and is in charge after 18.9 s** (orchestrator): takeover 18.9 s after BMC 1 stopped
- [147593 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [147596 ms] **BMC 1 continues** (ssh): running again
- [150184 ms] **The old BMC 1 stepped down 2.6 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [150185 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [150185 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [150187 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [151130 ms] **BMC 2 answered the leak report in 0.75 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [151130 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
