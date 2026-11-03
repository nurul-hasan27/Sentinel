# Run 20261031T201454-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [237 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [238 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [275 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [365 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [95870 ms] **BMC 2 answers on Redfish** (ssh): 95 s after the wait began
- [101831 ms] **BMC 1 answers on Redfish** (ssh): 101 s after the wait began
- [105887 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [108453 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [108488 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 5.0 s; copy 5 of 5 lines
- [108488 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [108489 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [108491 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [109650 ms] **BMC 1 answered the leak report in 0.97 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [109677 ms] **The partner's copy of the ledger has the leak hold after 0.0 s** (orchestrator): copied
- [109678 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [109678 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [109681 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [109681 ms] **BMC 1: kill** (orchestrator): kill
- [109787 ms] **BMC 1 killed** (ssh): process ended
- [109787 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [109790 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [127987 ms] **BMC 2 warned after 6.5 s and is in charge after 18.2 s** (orchestrator): takeover 18.2 s after BMC 1 stopped
- [130228 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [130228 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [130228 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [130229 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [131622 ms] **BMC 2 answered the leak report in 0.54 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [131622 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
