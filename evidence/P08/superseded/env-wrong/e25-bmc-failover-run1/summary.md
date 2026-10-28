# Run 20261027T163702-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [671 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [672 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [724 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [1021 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [139727 ms] **BMC 2 answers on Redfish** (ssh): 138 s after the wait began
- [170585 ms] **BMC 1 answers on Redfish** (ssh): 169 s after the wait began
- [180459 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [200970 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [202066 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 26.0 s; copy 5 of 5 lines
- [202067 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [202067 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [202075 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [203978 ms] **BMC 1 answered the leak report in 1.4 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [204642 ms] **The partner's copy of the ledger has the leak hold after 0.7 s** (orchestrator): copied
- [204643 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [204643 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [204646 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [204646 ms] **BMC 1: kill** (orchestrator): kill
- [204647 ms] **BMC 1 killed** (ssh): process ended
- [204648 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [204653 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [223014 ms] **BMC 2 warned after 6.2 s and is in charge after 18.4 s** (orchestrator): takeover 18.4 s after BMC 1 stopped
- [225429 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [225430 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [225430 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [225433 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [227026 ms] **BMC 2 answered the leak report in 1.18 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [227027 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
