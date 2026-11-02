# ADR 0055 · Hitless research: which approaches R3 tests, and the word "bounded"
Date: 2026-11-02 · Phase: P07h · Status: proposed (waits for the R3 stage approval)

## Context
R1 found no part of "hitless update" is a new mechanism and every precedent has a pause or a precondition (docs/research/hitless/02-prior-art.md, 03-novelty.md). Re-check on 2026-11-02 found four open pldm changes (96364–96367) that implement self-contained activation and report a test on a real board.

## Decision
- Test, in this order: A12 (as an independent test of the upstream series, applied as patches under `patches/pldm/` through `meta-sentinel`, never a parallel implementation), A1 (control), A2, A3. Adopt without rerun the existing measurements for A6 (E39b) and A5 (E37–E39). A7 (pldmd only) is a stretch. A4 not tested (no workload model). A9 reduced to soft-reboot. A8, A10, A11 dropped (reasons in 04-hypotheses.md).
- Use the word **bounded** (not hitless) in every result and brief, and label all results "emulated, not real hardware".
- Nothing is posted upstream by Claude. A Gerrit test report or mailing-list message is Nurul's own action after R3.

## Consequences
R3 needs one VM image build (about 1 h). If the series does not apply to pldm `71b1b2b` after 3 attempts, A12 is reported as "series not applied" with the conflicts, and R3 continues with A1, A2, A3. The series is unmerged and may change; the test report names the exact patch-set tested.

## Evidence and links
docs/research/hitless/04-hypotheses.md; Gerrit openbmc/pldm 96364, 96365, 96366, 96367, 90954, 93800 (public, read 2026-11-02); ADR 0032, 0033.
