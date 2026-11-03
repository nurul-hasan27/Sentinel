# P07h · Hitless research track (H3) — PLAN

Status: plan approved 2026-10-22; stages R1–R4 approved by Nurul with stage markers (R4 on 2026-11-03); phase closed 2026-11-03 as a prototype (see REPORT.md)   ·   Date: 2026-10-22
Builds on: P07 (prototype baseline, unchanged), ADR 0033. Full draft of questions and approaches: docs/research/hitless/R0-PROPOSAL-DRAFT.md (this plan adopts it as R0 content once approved).

## 1. In plain words
"Hitless" means a component takes new firmware and never goes dark. Nobody here has shown that is possible, so this is a **research track, not a build**. We ask the question honestly, read what others have done, pick the most promising ideas, test each one in the emulator with the same stopwatch, and write down what worked, what only works with conditions, what cannot work, and what needs real hardware. A clear "no" with evidence is a good result. We never claim "hitless" without a measured run.

## 2. Scope
In scope: question tree; source log with checked links; prior art and novelty statement; ranked hypotheses; experiments on the emulator with one common dark-time measurement (component, control and monitoring dark; 100 ms BMC-side, 500 ms host-side polling; 5 runs per approach; median and worst case; events lost vs kept); negative controls; verdicts; a recommended design; a manager brief.
Out of scope: anything needing real silicon; production claims; uploading BMC images through the update manager (D-014); changes to P07 evidence; posting anything upstream.
Hard rules: labels **[fact]/[reading]/[assumption]/[unknown]** on every statement; every emulated result says "emulated, not real hardware" and what it does not prove (our "device" is software we wrote, so a hand-over proves orchestration and the safety gate, not physics); public sources only; nothing about Dell iDRAC internals; the earlier AI-written scope page is a weak source and only supplies leads.

## 3. Stages and stops
| Stage | Content | Output | Effort | Cloud | Stop |
|---|---|---|---|---|---|
| R0 | adopt the frame (question tree, criteria, approach list) | docs/research/hitless/00-frame.md | 1 day | none | this plan's approval |
| R1 | source log, prior art, novelty; scout and web search | 01-source-log.md, 02-prior-art.md, 03-novelty.md | 3 days | none | APPROVED-R1 |
| R2 | rank and choose hypotheses, ADR | 04-hypotheses.md, ADR | 1 day | none | APPROVED-R2 |
| R3 | experiments, cheapest first (A1, A2, A3, A12; then A6–A11 as chosen; **A5 last, and only after P07a-H1 has built the thermal-plant emulator and `observe/dark-time` and you have accepted E37/E38**); R3 starts after the P07a-S review | 05-experiments.md, 06-results.md, run bundles | 6–9 days | 1–3 VM hours | APPROVED-R3 |
| R4 | verdicts, recommended design, build best survivor as blocks, manager brief | 07-verdicts.md, 08-design.md, 09-brief.md, devlog | 3–4 days | 0.5–1 VM hour | APPROVED-R4, then phase close |
Stage approvals are made by Nurul with the stage form of the approval script (needs plan approved and the previous stage approved). Until he has used it once himself, each is also noted with its time in the decision log. Work of a stage does not start before its marker exists (R0 work is the plan approval itself).

## 4. What already exists (to be extended in R1)
| Need | Found so far | Decision |
|---|---|---|
| Device activation semantics | DSP0267 activation-method bits in pldm/libpldm [fact, P07 sources]; libpldm FD does not handle activation-method modification [fact, upstream-status] | read, then test A12 in the emulator |
| Staged update and fast rollback | pldm Gerrit 93800 carried; P07 measured soft-reboot 67 s vs 103 s, staged vs baseline [fact, our evidence, emulated] | A1 control |
| Kernel live patch on arm32 | believed not offered [reading, verify in R1] | reading only |
| CRIU, kexec, systemd re-exec | not yet checked | R1 reading, test only if feasible |
| Precedents (CPU microcode late load, confidential-computing firmware hot update, NIC/storage live activation) | leads from the weak scope page, unverified | R1 reading |
Reuse register gets a row per source reused; clean-room file gets each new source.

## 5. Approaches (starting list, to be verified and ranked in R1/R2)
A1 staged + fast rollback (control) · A2 device hand-over with message boundary · A3 redundant lanes during activation · A4 hot-standby device pair · A5 BMC blind-window shortening (shares the thermal-plant emulator with P07a-H1; not duplicated) · A6 peer BMC · A7 single-daemon replace with state hand-off · A8 A/B userspace atomic switch · A9 kexec/soft-reboot · A10 kernel live patch (reading) · A11 CRIU (reading first) · A12 DSP0267 self-contained activation as hitless path · A13 precedent study. Each has "disproved if" and a timebox in the R0 draft. R2 may add or drop items with an ADR.

## 6. Method (common to every experiment)
- Dark time from probes only: last good answer before the event to first good answer after, for component, control and monitoring dark; fixed poll intervals; 5 runs; median and worst case; events lost vs kept (compared against a persistent source).
- Negative control: classic update (expected dark). One deliberate failure per promising approach (corrupt image, health regression) that must end in correct rollback through the P07 gate.
- Each experiment is a story plus a block on the same harness; run bundle saved; raw numbers in the results file; the verdict scale: works in the emulator / works with conditions / partly / not feasible (with evidence) / needs real hardware.
- Time limit per approach: 3 attempts or half a day, then report options.

## 7. Blocks and stories
Blocks: `observe/dark-time` (delivered by P07a-H1; reused, not duplicated); `lifecycle/handover` (candidate, only if R2 picks A2/A4 and R3 passes); blocks for other survivors are named in the R2 ADR. Story: **dark time compare** (one timeline per approach drawn from the real trace; before R4 it holds only measured approaches). Console: results table with honest labels (built / prototype / planned; "emulated, not real hardware").

## 8. Acceptance (research success, measurable)
| Check | Pass criterion | Evidence |
|---|---|---|
| Coverage | every approach in the final list has statement, experiment-or-reason, result, verdict on the scale | 07-verdicts.md |
| Sources | each [fact] has a link and date; weak sources flagged; clean-room file updated | 01-source-log.md |
| Novelty | statement of what is new in the combination, or "nothing new" | 03-novelty.md |
| Measurement | all numbers come from run bundles; same method for all; 5 runs, median and worst | runs/, evidence/P07h |
| Controls | negative control and one failure per promising approach | results |
| Honesty | each result lists what it does not prove | results |
| Reproducible | `sentinel run` of the compare story reproduces the table from the stored bundles | VERIFY.md |
| Docs | devlog entries; reuse register; ADRs; REPORT with plain summary first | – |
A negative result is a pass if it is proven and reproducible.

## 9. Documentation outputs
docs/research/hitless/00–09, docs/devlog entries per stage, ADR(s) from R2, block READMEs for any new block, LOG, VERIFY, REPORT.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback |
|---|---|---|
| Emulator hand-over proves only orchestration | certain | state this in every result; verdict "needs real hardware" where true |
| Sources behind paywalls or unavailable | medium | mark [unknown]; do not guess |
| A5 depends on P07a-H1 (thermal plant, dark-time block), not only on the S review | certain | A5 is scheduled last in R3 and starts only after H1 is accepted; if H1 is delayed, A5 is reported as "not tested" and R4 goes on without it; P07h never builds a second plant. A5 results inherit H1's limits: model plant, bench-emulated swap, real fan behaviour during reset unverified |
| Scope creep into building | medium | R4 builds only the best survivor, as blocks |
| Wishful claims | low with this plan | verifier subagent reviews each stage output for unsupported claims |

## 11. Effort and cloud cost
Effort 14–19 working days over four stops, R0–R2 mostly reading (can overlap P07a). Cloud: **2–4 VM hours, about $0.4–0.8; cap 6 h / $1.2.** Announce and deallocate every session.

## 12. Questions for Nurul
Proposed answers in bold.
1. **Adopt the R0 draft as the frame (question tree, criteria, approach list).** Accept?
2. **R0–R2 overlap with P07a; R3 starts after the P07a-S review; experiment A5 waits for P07a-H1 acceptance.** Accept?
3. **Stage approvals with the stage form of the approval script; I also copy each into the decision log until you have used it once.** Accept?
4. **A5 reuses the thermal-plant emulator and fixed numbers from P07a-H1 and is run last.** Accept?
5. **Verdict scale and the rule "negative but proven counts as success".** Accept?
6. **Cost cap 6 h / $1.2.** Accept?
