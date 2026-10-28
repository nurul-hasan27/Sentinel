# Run 20261027T234244-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [235 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [236 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [267 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [403 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [88028 ms] **BMC 2 answers on Redfish** (ssh): 87 s after the wait began
- [95669 ms] **BMC 1 answers on Redfish** (ssh): 95 s after the wait began
- [119473 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [121982 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [122080 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 12.3 s; copy 5 of 5 lines
- [122080 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [122080 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [122085 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [123152 ms] **BMC 1 answered the leak report in 0.81 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [124038 ms] **The partner's copy of the ledger has the leak hold after 0.9 s** (orchestrator): copied
- [124039 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [124039 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [124040 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [124041 ms] **BMC 1: pause** (orchestrator): pause
- [124048 ms] **BMC 1 paused** (ssh): answers nothing
- [124048 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [124051 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [142447 ms] **BMC 2 warned after 6.6 s and is in charge after 18.4 s** (orchestrator): takeover 18.4 s after BMC 1 stopped
- [144711 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [144714 ms] **BMC 1 continues** (ssh): running again
- [145854 ms] **The old BMC 1 stepped down 1.1 s after it woke up** (orchestrator): both claimed to be in charge for 0.6 s
- [145855 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [145855 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [145857 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [146576 ms] **BMC 2 answered the leak report in 0.53 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [146577 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
