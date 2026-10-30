# Run 20261030T025400-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [203 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [203 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [242 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [333 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [86408 ms] **BMC 2 answers on Redfish** (ssh): 86 s after the wait began
- [86671 ms] **BMC 1 answers on Redfish** (ssh): 86 s after the wait began
- [96792 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [99007 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [99043 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 4.7 s; copy 5 of 5 lines
- [99044 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [99044 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [99046 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [99945 ms] **BMC 1 answered the leak report in 0.74 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [100506 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [100507 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [100507 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [100509 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [100509 ms] **BMC 1: pause** (orchestrator): pause
- [100511 ms] **BMC 1 paused** (ssh): answers nothing
- [100511 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [100514 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [118828 ms] **BMC 2 warned after 6.0 s and is in charge after 18.3 s** (orchestrator): takeover 18.3 s after BMC 1 stopped
- [123568 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [123569 ms] **BMC 1 continues** (ssh): running again
- [126141 ms] **The old BMC 1 stepped down 2.6 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [126142 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [126142 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [126144 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [126927 ms] **BMC 2 answered the leak report in 0.63 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [126927 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
