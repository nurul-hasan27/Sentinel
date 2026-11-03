# Run 20261101T012003-e25b-split-brain — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [263 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [263 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [305 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [415 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [96123 ms] **BMC 1 answers on Redfish** (ssh): 95 s after the wait began
- [96802 ms] **BMC 2 answers on Redfish** (ssh): 96 s after the wait began
- [109175 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [119034 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [119070 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 20.6 s; copy 5 of 5 lines
- [119071 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [119071 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [119073 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [120658 ms] **BMC 1 answered the leak report in 1.32 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [121232 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [121232 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [121232 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [121234 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [121234 ms] **BMC 1: pause** (orchestrator): pause
- [121236 ms] **BMC 1 paused** (ssh): answers nothing
- [121236 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [121239 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [140377 ms] **BMC 2 warned after 6.7 s and is in charge after 19.1 s** (orchestrator): takeover 19.1 s after BMC 1 stopped
- [142639 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [142641 ms] **BMC 1 continues** (ssh): running again
- [145859 ms] **The old BMC 1 stepped down 3.2 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [145859 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [145860 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [145900 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [148368 ms] **BMC 2 answered the leak report in 1.52 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [148372 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
