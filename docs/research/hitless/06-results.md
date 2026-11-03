# P07h · 06 Results (R3, 2026-11-02): A1 control and A12 test of the open pldm series
All numbers: emulated, not real hardware (QEMU `-M ast2600-evb`, software-written device). Dark time as in ADR 0032. Evidence: evidence/P07h-A1, evidence/P07h-A12, evidence/P07h/R3-A12.

## What was tested
Open pldm Gerrit changes 96364–96367 (self-contained activation; created 2026-10-27, unmerged, no human review yet at read time). They apply only on pldm `dfb79e8`, not on our old pin `71b1b2b`, so a **research branch** (`p07h-r3-pldm-series`) moves pldm to `dfb79e8`, carries the four changes unchanged, and re-ports our four local patches on top (one name clash needed a fix, patch 0008). The old pin and the s17/s19 evidence images are untouched. Image: `p07h-s20` (sha 9a102a5abe99).

## Results (medians / worst; window = transfer + activation as in ADR 0032)
| Run set | Runs (all passed) | Window s | Device silent s | Did the BMC check that the device came back? |
|---|---|---|---|---|
| A1 control: E20b one-step, old pin (s17) | 5 | 22.9 / 42.4 | 3.00 / 3.00 | no status check seen |
| A1 control: E20 staged, old pin (s17) | 5 | 3.0 / 3.0 | 3.00 / 3.00 | – |
| **E20c self-contained, series (s20)** | 5 | 38.8 / 42.8 | 3.00 / 3.00 | **yes, 5/5: GetStatus reports IDLE at +6.3 s (max 6.5 s) after ActivateFirmware** |
| E20c self-contained, old pin (s19) | 3 | 39.1 / 41.3 | 3.00 / 3.00 | **no, 0/3** |
| E20b one-step, series (s20) | 3 | 36.9 / 40.4 | 3.00 / 3.00 | yes, 3/3, +6.3 s |
| E20 staged, series (s20) regression | 3 | 3.0 / 3.0 | 3.00 / 3.00 | – |
The window varies mostly with the emulated transfer time (the device stays silent 3.0 s every time). Note on the E20b/E20c rows on s20: on that image even the E20b package sends ActivateFirmware with the self-contained bit set (the series decides it from the package and device capabilities), on s19 the bit is 0; so those rows show the series' check, not an unchanged old path.

## What the evidence says
1. **Series ported and working in the emulator:** all four changes build and run on `dfb79e8`; our lifecycle stories (one-step, staged, self-contained) still pass 11/11 with our patches re-ported on top. `make test` 696 passed / 2 skipped.
2. **The visible difference is verification, not speed.** The old pldmd sends ActivateFirmware (self-contained bit set, device answers with an estimate of 3 s) and then considers the job done without asking the device again. The series adds a GetStatus poll and finds the device back in IDLE about 6.3 s later (first poll after the 3 s estimate plus the poll interval). The device was silent 3.0 s in both cases, so **dark time is unchanged; what changes is that the BMC now knows the device came back** (0 of 3 vs 5 of 5 runs). [measured from packet captures, evidence/P07h-A12/final/*/serial-a.pcap]
3. **Dark time is bounded, not zero:** 3.0 s of device silence in every run, as declared by the device's estimate. Consistent with R1: "hitless" means bounded and declared.
4. **Overlap found between two open changes:** Gerrit 93800 (staged state) and 96366 (self-contained activation) both track activation methods; combining them conflicts in 9 places across 5 files and needed a manual merge (kept 96366's data model; 93800's pending-method report fed from it). A name clash broke the build once. Useful to tell the authors.

## R3 part 2 (2026-11-03): failure case and A3 lane cut
| Run set | Image | Runs | Result |
|---|---|---|---|
| E20d: device promises 3 s but stays silent 40 s; story asserts "update failed" | old pin (s19) | 3 | assertion fails 3/3 as expected: old pldmd reports **activated** (it never checks the device) |
| E20d | series, first watcher (s20) | 3 | assertion fails 3/3: pldmd logs "Self-contained activation timed out" but our update watcher had no rule for it, so the ledger had no failure (outcome "timeout") |
| E20d | series + watcher rule (s21) | 3 | **passes 3/3**: ledger records "the device did not come back after self-contained activation (the update agent timed out waiting)" |
| E20c regression | s21 | 1 | passes |
| E20e: cable cut 8 s at the moment of activation | series (s20) | 3 | passes 3/3; first GetStatus answer +8.7 to +8.8 s, i.e. right after the cable returned: the BMC kept asking and saw the device come back |
| E20e | old pin (s19) | 3 | passes 3/3 but never asks the device (no GetStatus), so it cannot tell |

What this adds:
- **Failure is now caught and recorded:** with the series, a device that does not return inside the advertised window ends the update as failed instead of silent success. The extra watcher rule is ours (sentinel-update-task-watch); it matches a pldmd log line, so it is a prototype link between two projects, not upstream code.
- **The BMC rode out a cut cable** (8 s, longer than the 3 s promise): the first GetStatus answer came right after the cable returned (+8.7 to +8.8 s). The capture holds no requests during the cut, so that the BMC kept asking is inferred from the answer, not seen.
- **A3 as planned (traffic moving to a second lane) was not tested:** MCTP has no lane-failover for a firmware session (R1), so A3 was run as "temporary loss of the cable during activation". Only the serial lane was cut; the I²C-stall problem was not involved.
- Limits: 3 runs per set here (5 for the main A12 set); emulator only; the 40 s and 8 s values were chosen by us.
- Unit tests: `make test` 696 passed / 2 skipped (evidence/P07h-A12/make-test-r3-final.log).
- Not run in R3: A2 (device hand-over), A7 stretch.

## Not shown (honest limits)
- **Runs per set:** the plan asked for 5 runs per approach. Sets with fewer: E20c on s19 (3), E20b and E20 on s20 (3), E20d (3 per image), E20e (3 per image), E20c on s21 (1), E20 on s19 control has 5. Medians over 3 runs are weak.
- **Planes:** dark time was measured with the common method for the device plane only. Control and monitoring planes rely on E37-E39b, which use different probes (thermal model, hold-watch).
- **Rollback after the failure case (E20d) was not exercised**; E20d ends with the failure recorded. No failure case exists for A3.
- **Patch sets tested** (read 2026-11-02): 96364 patch set 2 (d84ebbc64cde), 96365 ps1 (275147626b37), 96366 ps2 (ca1b3992d600), 96367 ps1 (d684619c3c6a). Applying the saved Gerrit patches (evidence/P07h/R3-A12) and our exported 0001-0004 gives the identical tree.
- **No executable 'dark time compare' story** exists; the comparison is the table in 09-brief.md built from saved runs.
- Real hardware (the Vera C2 result in 96366's commit text is the author's, not ours). Real devices may stay silent longer or fail to return.
- A2 (hand-over) was not run. The failure case and the lane cut are in the R3 part 2 section above.
- Dark time per plane (component, control, monitoring) was measured for the component plane only; control and monitoring planes use the existing E37–E39b evidence (A5/A6, 04-hypotheses.md).
- The ported 93800 code duplicates the series' activation tracking (technical debt, noted in patch 0006).
- E20c runs used the commit before a unit-test-only fix (`p.get("activation")`); code paths exercised are identical.

## What you can share
- A reproducible test of an unmerged upstream change with numbers, a port to a newer pldm base, and two concrete review notes (verification added; overlap with 93800). Posting anything to Gerrit or the list is Nurul's own step and needs the clean-room check (docs/clean-room.md lists the sources).
