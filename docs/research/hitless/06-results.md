# P07h · 06 Results (R3, 2026-11-02): A1 control and A12 test of the open pldm series
All numbers: emulated, not real hardware (QEMU `-M ast2600-evb`, software-written device). Dark time as in ADR 0032. Evidence: evidence/P07h-A1, evidence/P07h-A12, evidence/P07h/R3-A12.

## What was tested
Open pldm Gerrit changes 96364–96367 (self-contained activation; created 2026-10-27, unmerged, no human review yet at read time). They apply only on pldm `dfb79e8`, not on our old pin `71b1b2b`, so a **research branch** (`p07h-r3-pldm-series`) moves pldm to `dfb79e8`, carries the four changes unchanged, and re-ports our four local patches on top (one name clash needed a fix, patch 0008). The old pin and the s17/s19 evidence images are untouched. Image: `p07h-s20` (sha 9a102a5abe99).

## Results (medians / worst; window = transfer + activation as in ADR 0032)
| Run set | Runs (all passed) | Window s | Device silent s | Did the BMC check that the device came back? |
|---|---|---|---|---|
| A1 control: E20b one-step, old pin (s19) | 5 | 22.9 / 42.4 | 3.00 / 3.00 | no status check seen |
| A1 control: E20 staged, old pin (s19) | 5 | 3.0 / 3.0 | 3.00 / 3.00 | – |
| **E20c self-contained, series (s20)** | 5 | 38.8 / 42.8 | 3.00 / 3.00 | **yes, 5/5: GetStatus reports IDLE at +6.3 s (max 6.5 s) after ActivateFirmware** |
| E20c self-contained, old pin (s19) | 3 | 39.1 / 41.3 | 3.00 / 3.00 | **no, 0/3** |
| E20b one-step, series (s20) regression | 3 | 36.9 / 40.4 | 3.00 / 3.00 | yes, 3/3, +6.3 s |
| E20 staged, series (s20) regression | 3 | 3.0 / 3.0 | 3.00 / 3.00 | – |
The window varies mostly with the emulated transfer time (the device stays silent 3.0 s every time).

## What the evidence says
1. **Series ported and working in the emulator:** all four changes build and run on `dfb79e8`; our lifecycle stories (one-step, staged, self-contained) still pass 11/11 with our patches re-ported on top. `make test` 696 passed / 2 skipped.
2. **The visible difference is verification, not speed.** The old pldmd sends ActivateFirmware (self-contained bit set, device answers with an estimate of 3 s) and then considers the job done without asking the device again. The series adds a GetStatus poll and finds the device back in IDLE about 6.3 s later (first poll after the 3 s estimate plus the poll interval). The device was silent 3.0 s in both cases, so **dark time is unchanged; what changes is that the BMC now knows the device came back** (0 of 3 vs 5 of 5 runs). [measured from packet captures, evidence/P07h-A12/final/*/serial-a.pcap]
3. **Dark time is bounded, not zero:** 3.0 s of device silence in every run, as declared by the device's estimate. Consistent with R1: "hitless" means bounded and declared.
4. **Overlap found between two open changes:** Gerrit 93800 (staged state) and 96366 (self-contained activation) both track activation methods; combining them conflicts in 9 places across 5 files and needed a manual merge (kept 96366's data model; 93800's pending-method report fed from it). A name clash broke the build once. Useful to tell the authors.

## Not shown (honest limits)
- Real hardware (the Vera C2 result in 96366's commit text is the author's, not ours). Real devices may stay silent longer or fail to return.
- No failure case yet for the series (device never returns to IDLE inside the advertised window): not run, so retry and deadline behaviour is untested here. A2 (hand-over) and A3 (lane cut during activation) were not run in this stage.
- Dark time per plane (component, control, monitoring) was measured for the component plane only; control and monitoring planes use the existing E37–E39b evidence (A5/A6, 04-hypotheses.md).
- The ported 93800 code duplicates the series' activation tracking (technical debt, noted in patch 0006).
- E20c runs used the commit before a unit-test-only fix (`p.get("activation")`); code paths exercised are identical.

## What you can share
- A reproducible test of an unmerged upstream change with numbers, a port to a newer pldm base, and two concrete review notes (verification added; overlap with 93800). Posting anything to Gerrit or the list is Nurul's own step and needs the clean-room check (docs/clean-room.md lists the sources).
