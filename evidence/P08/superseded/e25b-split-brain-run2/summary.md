# Run 20261027T165240-e25b-split-brain — FAILED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [306 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [307 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [349 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [478 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [169939 ms] **BMC 2 answers on Redfish** (ssh): 169 s after the wait began
- [177010 ms] **BMC 1 answers on Redfish** (ssh): 176 s after the wait began
- [185793 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [190190 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [190275 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 8.8 s; copy 5 of 5 lines
- [190276 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [190277 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [190290 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [192633 ms] **BMC 1 answered the leak report in 1.84 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [198940 ms] **The partner's copy of the ledger has the leak hold after 6.3 s** (orchestrator): copied
- [198943 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [198944 ms] **Presenter pause** (orchestrator): The BMC in charge is frozen.
- [198946 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [198946 ms] **BMC 1: pause** (orchestrator): pause
- [198954 ms] **BMC 1 paused** (ssh): answers nothing
- [198954 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [198960 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [213982 ms] **BMC 2 warned after 3.2 s and is in charge after 15.0 s** (orchestrator): takeover 15.0 s after BMC 1 stopped
- [216467 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [216469 ms] **BMC 1 continues** (ssh): running again
- [226741 ms] **The old BMC 1 stepped down 10.3 s after it woke up** (orchestrator): both claimed to be in charge for 0.0 s
- [226743 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): 10.3 s
