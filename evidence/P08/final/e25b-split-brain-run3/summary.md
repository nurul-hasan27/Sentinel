# Run 20261027T234516-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [316 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [317 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [349 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [459 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [85603 ms] **BMC 1 answers on Redfish** (ssh): 85 s after the wait began
- [91025 ms] **BMC 2 answers on Redfish** (ssh): 90 s after the wait began
- [135385 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [138328 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [138384 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 5.5 s; copy 5 of 5 lines
- [138384 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [138384 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [138390 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [139650 ms] **BMC 1 answered the leak report in 1.0 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [139699 ms] **The partner's copy of the ledger has the leak hold after 0.0 s** (orchestrator): copied
- [139699 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [139699 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [139701 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [139701 ms] **BMC 1: pause** (orchestrator): pause
- [139707 ms] **BMC 1 paused** (ssh): answers nothing
- [139707 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [139713 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [158734 ms] **BMC 2 warned after 6.7 s and is in charge after 19.0 s** (orchestrator): takeover 19.0 s after BMC 1 stopped
- [161172 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [161174 ms] **BMC 1 continues** (ssh): running again
- [161827 ms] **The old BMC 1 stepped down 0.7 s after it woke up** (orchestrator): both claimed to be in charge for 0.1 s
- [161827 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [161828 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [161829 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [163065 ms] **BMC 2 answered the leak report in 0.96 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [163065 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
