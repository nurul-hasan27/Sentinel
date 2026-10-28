# Run 20261027T233803-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [219 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [220 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [249 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [395 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [84511 ms] **BMC 2 answers on Redfish** (ssh): 84 s after the wait began
- [86276 ms] **BMC 1 answers on Redfish** (ssh): 85 s after the wait began
- [96576 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [99010 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [99042 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 5.3 s; copy 5 of 5 lines
- [99043 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [99043 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [99047 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [99833 ms] **BMC 1 answered the leak report in 0.61 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [100394 ms] **The partner's copy of the ledger has the leak hold after 0.6 s** (orchestrator): copied
- [100394 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [100394 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [100395 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [100395 ms] **BMC 1: kill** (orchestrator): kill
- [100396 ms] **BMC 1 killed** (ssh): process ended
- [100396 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [100399 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [119040 ms] **BMC 2 warned after 6.4 s and is in charge after 18.6 s** (orchestrator): takeover 18.6 s after BMC 1 stopped
- [123292 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [123292 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [123293 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [123294 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [124370 ms] **BMC 2 answered the leak report in 0.94 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [124371 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
