# Demo runbook · P08 Scale and power (about 20 minutes, everything live on the Mac)

**Say this first, and keep the banner on screen: "emulated, not real hardware; model power and estimated carbon".** Every result is a real run of real emulators and a real OpenBMC image (`evb-ast2600-p08-s15`). Nothing is replayed from invented data.

Start the console once: `make console-build` then `make console`, open http://localhost:8765. Live stories start from **Scenarios** ("Run live", "Step" to pause); finished runs open from **Evidence**. The new **Rack** screen shows the failover and the power chart side by side (`#/rack/<failoverRun>/<powerRun>`).

## The one-minute story for a manager
"One BMC is easy. A rack has many. We made the main BMC list the others as one rack, made a second BMC take over with the safety hold still on when the first dies, kept the rack under its power budget during a surge, published the numbers in the standard monitoring format, and put a carbon estimate beside them. Each claim has a story and a saved run."

## Run order
| # | Story | Command | What to point at |
|---|---|---|---|
| 1 | **A rack through one BMC** `E24` (about 8 min; show recorded) | `sentinel run stories/e24-rack-aggregation.yaml` | Two more emulated BMCs join. The main BMC lists three managers; a satellite's answer through the main BMC equals its own answer. One satellite is frozen: it is reported unreachable, the main BMC still answers its own. Released: back in the list. |
| 2 | **A second BMC takes over** `E25` | `sentinel run stories/e25-bmc-failover.yaml` | A leak hold is on; the active BMC is killed; the partner warns after about 6 s and is in charge after 18.1-18.6 s (limit 20, thin margin), the hold is still on, a new leak is answered. The ledger shows `peer_takeover` and `hold_inherited`. |
| 3 | **Split brain** `E25b` | `sentinel run stories/e25b-split-brain.yaml` | The old BMC is frozen, the partner takes over, the old one wakes up and steps down (0.7-5.9 s in the final runs). Both in charge for at most 0.6 s. This covers a frozen BMC that wakes up; a real network split, where both stay Active until they can talk again, is not tested. |
| 4 | **Power surge capped** `E26` | `sentinel run stories/e26-surge-capping.yaml` | Model rack demand goes to 1300 W against a 1000 W budget. The Coordinator caps to 950 W (read back), power is back under budget in seconds, the cap is lifted after demand stays low. Open the Rack screen for the chart. Variant `--set cap_fail=true`: the cap is refused, the failure is ledgered and escalated. |
| 5 | **Monitoring page and carbon** `E40` | `sentinel run stories/e40-metrics-and-carbon.yaml` | The BMC's page on port 9101 is accepted by the reference OpenMetrics parser; holds and ledger length equal the BMC's own numbers; the carbon line says energy times intensity, region GB, year 2024, 125 g/kWh, "estimate". |
| 6 | **Cable put back** `E41` | `sentinel run stories/e41-lane-recovery.yaml` | Reports over the I²C lane, cable cut for 60 s, cable put back, reports continue (6 of 6 runs). |

Tip for time: do 2, 4, 5 live (about 12 minutes); show 1, 3, 6 from **Evidence**.

## Questions to expect, and the honest answers
- **"Is this real hardware?"** No. QEMU, emulated devices, a model rack and a model power supply. Real timings, real power behaviour and real failover over a dedicated link are the next step.
- **"Is the failover the upstream design?"** No. It is our small prototype; the upstream redundant-BMC work (Gerrit 71535, design 70233) is open and only watched. Heartbeats travel over the bench network.
- **"Is the carbon number real?"** It is an estimate: model energy times a published grid average (NESO 2024 for GB; EPA eGRID2023 for US). Not a measurement.
- **"What did you not do?"** Re-discovery of a really reset device after a cable cut (the emulator cannot model it), a network split between two healthy BMCs, rack-level holds read by the aggregator, a restart-and-re-register story for a satellite (E24 pauses and resumes it), a ramp-rate limit, signed ledger checkpoints between the pair, the drain advisor (reading only, S8 stretch), hardware validation, and the P07a items still open (TPM key, finding F4, E39b).
- **"Does it stop root?"** No; unchanged from P07a.

## If something misbehaves live
`make bench-down-local`, start again. Timing is sensitive to Mac load: close other apps. A failed run is not hidden: open it in Evidence. During preparation we saw 2 of 3 E24 runs fail on a dropped first request; the block now retries and shows the attempt (see DEVIATIONS 10).
