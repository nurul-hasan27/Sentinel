# P07h · 04 Hypotheses: ranked and chosen (R2, 2026-11-02)
Plain English: out of 13 ideas for updating firmware without stopping service, which ones are worth testing, in what order, and what each test can and cannot prove. Public sources only. Everything we run is "emulated, not real hardware".

## What changed since R1 (re-checked 2026-11-02, Gerrit REST, public)
- **Four open pldm changes now implement self-contained activation:** 96364 (erase queued requests in place), 96365 (check GetStatus after component apply), 96366 (support self-contained activation: poll GetStatus until IDLE or a deadline, retry temporary silence inside the advertised window, reject failed outcomes), 96367 (refresh inventory after updates). All NEW (not merged), created 2026-10-27, last updated 2026-10-30, author P Arun Kumar Reddy, no human review votes yet. 96366's commit text says it was tested on a real board ("Vera C2", two CPUs activated without a pldmd restart or BMC reboot; with the OnReset method the old version stayed active until a power cycle). [fact: Gerrit text; the hardware claim is the author's, not ours]
- Consequence for **A12**: do not write a parallel patch (R1 already said so). Apply the four-change series as patches under `patches/pldm/`, test it on our bench, and report. Our base is pldm `71b1b2b`; applying may conflict (timebox: 3 attempts).
- 90954 (request bit) is still NEW, last updated 2026-10-22. 93800 (wait for manual activation) is still NEW.

## Ranking (value for the manager and for upstream, per cost; "done" = already measured in P07a–P09)
| Rank | ID | Verdict for R3 | Why | Already have | R3 work | Cost |
|---|---|---|---|---|---|---|
| 1 | A12 | **TEST** (reframed: independent test of upstream series 96364–96367) | The only item that touches a live upstream change; a measured test report with dark time per plane is something upstream reviewers can use. Not new mechanism, new evidence. | Emulated PLDM device with activation bits (P07) | Apply series, build image on VM, run 3 activation modes (automatic, self-contained, medium reset), record dark time per plane; one failure case (device never reaches IDLE) | 1 image build (VM ~1 h), 2 days |
| 2 | A1 | **MEASURE** (control) | Every other number is compared to it. | P07 staged update runs | Re-measure with the common dark-time method, 5 runs | 0.5 day, Mac |
| 3 | A2 | **TEST** | Hand-over on a message boundary is what the OCP GPU and Caliptra papers describe; PLDM has no concept for it, so a clean emulator test is useful. Proves orchestration and the safety gate only. | Device model, rollback | Two-bank device model, hand-over at a message boundary, undo | 1.5 days, Mac |
| 4 | A6 | **ADOPT existing evidence** | Peer BMC takeover is done: E39b 3/3, takeover ~18 s of a 20 s budget, hold kept (default image only; hardened not run). IBM's redundant-BMC work is reuse, not duplicate. | E39b runs (P09 Stage A and 2026-11-02 review fixes) | Put E39b numbers in the common table; do not rerun | 0.2 day |
| 5 | A5 | **ADOPT existing evidence** | Blind window: E37 classic loses host work, E38 prepared 3/3 safe, E39 damaged image 3/3. Fans are a model plant, so real fan behaviour during reset is unverified. | E37–E39 bundles, `observe/dark-time` block | Same: common table, with the model-plant limit stated | 0.2 day |
| 6 | A3 | **TEST (reuse failover)** | Lane failover and re-discovery already exist; the new question is whether control stays up during a self-contained activation. Known risk: I²C stall (cause not found). | three-lane-failover, lane re-discovery (P09 A) | Run A12's activation with lane A cut mid-way; measure control-dark | 1 day, Mac |
| 7 | A7 | **STRETCH, pldmd only** | Daemon restart with state hand-off is the cheapest of the BMC-userspace ideas, and a pldmd-restart story already exists. Only if time remains. | P06 pldmd-restart failover story | Measure what is lost on a pldmd restart during an activation | 1 day |
| 8 | A4 | **NOT TESTED** (reason recorded) | Needs a way to see from outside that a workload is drained; we have no workload model. Revisit with real hardware. | – | – | – |
| 9 | A9 | **REDUCED to soft-reboot** | kexec blocked on SMP AST2600 (R1). Soft-reboot measured in P07: 67 s against 103 s (emulated). | P07 numbers | Re-use number, add D-Bus-restart note | 0 |
| 10 | A8 | **DROP** | Soft-reboot restarts D-Bus and every service, so monitoring is still dark; no gain over A9. | – | – | – |
| 11 | A11 | **DROP** | CRIU absent in the OpenBMC kernel config, no recipe; low value for the cost. | – | – | – |
| 12 | A10 | **DROP** | Kernel live patching is not offered on 32-bit ARM (agrees with ADR 0032). | – | – | – |
| 13 | A13 | **DONE** | Precedent study finished in R1: every precedent has a pause or a precondition. | 02-prior-art.md | – | – |

## What R3 will measure (unchanged method from R0, written down so it cannot drift)
Dark time = last good answer before the event to first good answer after, from probes, never typed. Planes: component, control, monitoring. Poll 100 ms (BMC side), 500 ms (host side). 5 runs per tested approach; median and worst case; events lost versus kept. A negative control (A1) and one deliberate failure per tested approach, each ending in a correct rollback. Every result states what it does not prove.

## What we will be able to say, and what we will not
- **Can say (if R3 passes):** an independent, reproducible test of the open pldm self-contained-activation series on an emulated bench, with dark time per plane; a common dark-time table across approaches that includes our own measured peer takeover and blind-window results.
- **Cannot say:** that any approach is hitless on real hardware; that the Vera C2 result is ours; that upstream will merge anything. "Hitless" in the sources always means bounded and declared, so our word is **bounded**.
- **Gemini's summary, checked:** its three architecture tiers match this ranking (A6 and A5 for the BMC, A12 for the device). Two claims need our labels: "zero loss of accelerator error reports" is true only for our default-image E39b runs in the emulator; "soft-reboot 103 s to 67 s" is a QEMU number, not a hardware number.

## Outward actions (need Nurul's explicit yes, nothing sent by Claude)
Posting a test report on Gerrit 96364–96367 (from Nurul's account), and any message to the OpenBMC list, are Nurul's own steps, after R3 results exist and the clean-room check is done.

## Open points for Nurul
1. Approve this ranking and ADR 0055 by creating the R3 marker yourself (`scripts/approve.sh P07h R3`).
2. R3 needs one VM image build (about 1 h, about $0.2). OK to use the VM then?
