# Run 20261027T234013-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [251 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [251 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [293 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [450 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [84633 ms] **BMC 1 answers on Redfish** (ssh): 84 s after the wait began
- [99112 ms] **BMC 2 answers on Redfish** (ssh): 98 s after the wait began
- [111906 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [116168 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [116200 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 6.7 s; copy 5 of 5 lines
- [116201 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [116201 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [116206 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [117021 ms] **BMC 1 answered the leak report in 0.63 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [117575 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [117575 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [117575 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [117577 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [117577 ms] **BMC 1: pause** (orchestrator): pause
- [117584 ms] **BMC 1 paused** (ssh): answers nothing
- [117584 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [117588 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [136806 ms] **BMC 2 warned after 6.7 s and is in charge after 19.2 s** (orchestrator): takeover 19.2 s after BMC 1 stopped
- [139013 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [139015 ms] **BMC 1 continues** (ssh): running again
- [144870 ms] **The old BMC 1 stepped down 5.9 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [144871 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [144871 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [144877 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [145891 ms] **BMC 2 answered the leak report in 0.79 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [145891 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
