# Run 20261027T233330-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [266 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [266 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [299 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [521 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [73870 ms] **BMC 2 answers on Redfish** (ssh): 73 s after the wait began
- [86277 ms] **BMC 1 answers on Redfish** (ssh): 85 s after the wait began
- [107921 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [117474 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [117743 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 12.3 s; copy 5 of 5 lines
- [117744 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [117744 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [117750 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [120978 ms] **BMC 1 answered the leak report in 3.01 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [121535 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [121536 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [121536 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [121538 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [121538 ms] **BMC 1: kill** (orchestrator): kill
- [121539 ms] **BMC 1 killed** (ssh): process ended
- [121539 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [121543 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [139642 ms] **BMC 2 warned after 6.3 s and is in charge after 18.1 s** (orchestrator): takeover 18.1 s after BMC 1 stopped
- [141872 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [141872 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [141872 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [141874 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [142489 ms] **BMC 2 answered the leak report in 0.51 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [142489 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
