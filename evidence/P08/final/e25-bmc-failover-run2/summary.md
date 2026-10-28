# Run 20261027T233558-e25-bmc-failover — PASSED

Emulated BMC, not real hardware. Every line below is an event recorded in trace.jsonl.

- [255 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): step 1 started
- [255 ms] **Two emulated BMCs (1 and 2) are switched on** (orchestrator): booting
- [292 ms] **Emulated BMC 1 switched on** (ssh): ports ssh 2232, https 2453
- [425 ms] **Emulated BMC 2 switched on** (ssh): ports ssh 2242, https 2463
- [91105 ms] **BMC 2 answers on Redfish** (ssh): 90 s after the wait began
- [91397 ms] **BMC 1 answers on Redfish** (ssh): 91 s after the wait began
- [95734 ms] **BMC 1 is told its job: active** (orchestrator): partner BMC 2
- [98169 ms] **BMC 2 is told its job: passive** (orchestrator): partner BMC 1
- [98216 ms] **The pair is formed: BMC 1 in charge, BMC 2 keeps a copy of its ledger** (orchestrator): 5.2 s; copy 5 of 5 lines
- [98217 ms] **Start two emulated BMCs as a pair: one in charge, one waiting** (orchestrator): passed
- [98217 ms] **Presenter pause** (orchestrator): Water is reported to the BMC in charge. It sets a hold; the waiting BMC copies the ledger.
- [98222 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 3 started
- [99248 ms] **BMC 1 answered the leak report in 0.88 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [99282 ms] **The partner's copy of the ledger has the leak hold after 0.0 s** (orchestrator): copied
- [99282 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
- [99282 ms] **Presenter pause** (orchestrator): The BMC in charge is killed.
- [99284 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): step 5 started
- [99284 ms] **BMC 1: kill** (orchestrator): kill
- [99285 ms] **BMC 1 killed** (ssh): process ended
- [99285 ms] **Freeze, kill or revive one of the emulated BMCs** (orchestrator): passed
- [99288 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): step 6 started
- [117566 ms] **BMC 2 warned after 6.4 s and is in charge after 18.3 s** (orchestrator): takeover 18.3 s after BMC 1 stopped
- [119718 ms] **On BMC 2 the open holds are: leak-critical** (orchestrator): 1 inherited entries, 1 takeover entry
- [119718 ms] **After the active BMC stopped: does the partner take over, keep the safety hold, and does the old one step down?** (orchestrator): passed
- [119719 ms] **Presenter pause** (orchestrator): More water, reported to the new BMC in charge.
- [119720 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): step 8 started
- [120199 ms] **BMC 2 answered the leak report in 0.38 s** (orchestrator): isolate-and-power-off (leak-critical); open holds: leak-critical
- [120199 ms] **Tell one BMC of the pair that water was found, and see it answer** (orchestrator): passed
