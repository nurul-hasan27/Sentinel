# P05 · Acknowledgement-latency spikes: where they come from (carried item 2)

Method: `bench/latency-experiment.py` boots the P04 (fixed) image, sends 1,000 CPER reports over lane A and times each acknowledgement (device-side timeout 1.0 s, 2 retries). "Late" = a report whose acknowledgement took over 0.95 s (it was resent). Raw data: `evidence/P05/latency/results.jsonl`. Emulated BMC (QEMU TCG) on a Mac; not hardware timing.

| Condition | median s | p99 s | late per 1,000 | resends |
|---|---|---|---|---|
| baseline, probes on (run 1) | 0.157 | 0.373 | 2 | 3 |
| baseline, probes on (run 2) | 0.169 | 0.476 | 2 | 2 |
| probes off (run 1) | 0.103 | 0.293 | 2 | 3 |
| probes off (run 2) | 0.207 | 0.270 | 2 | 3 |
| probes off, Coordinator stopped | 0.104 | 0.385 | 6 | 8 |
| probes off, spdmd stopped | 0.106 | 0.319 | 3 | 5 |
| probes off, Coordinator + spdmd stopped | 0.094 | 0.353 | 1 | 2 |
| **probes on, 4 busy loops on the Mac** | **0.603** | **3.028** | **59** | 89 |

## What the data says
1. **The owner is host CPU contention.** With the Mac busy, late acknowledgements rise from 1–6 to 59 per 1,000 and arrive in bursts of consecutive reports (3 s each = all three tries timed out). The emulated BMC only advances when QEMU gets CPU time.
2. Our BMC services are not the cause: stopping the Coordinator, spdmd, or both did not reduce the rate (1–6, within run-to-run noise of 1–6).
3. Our watchers (journal and D-Bus probes) cost median time (0.16 s vs 0.10 s) but not late acknowledgements.
4. The P04 figure (20 per 1,000) was measured while other heavy work ran on the same Mac. A quiet machine gives about 2 per 1,000; a stall of up to ~3 s (one stuck QEMU scheduling slice) still happens about twice per 1,000.

## Fix (only what the data justifies; nothing on the BMC)
- Lane stories take an explicit `ack_timeout_s` (the block already had it, default 1.0 s) and the failover stories set it to 4.0 s so a ≤3 s host stall is not mistaken for a dead cable; a real cable cut still costs one timeout per try and is detected.
- The bench prints a host-load warning before lane stories (load average over cores) so a noisy run is recognised instead of blamed on the BMC.
- Verified in task 11: each failover story passes 3/3 in a row.

## Check on the P05 image (story conditions)
E01 (1,000 reports, default 1.0 s timeout) run once from the evidence batch: 5 reports unconfirmed (10 "no answer" events) on a quiet host. The isolated experiment above gave about 2 per 1,000 on the P04 image. The remaining difference is inside run-to-run noise of this experiment (1 to 6), but E01 was not repeated three times.
