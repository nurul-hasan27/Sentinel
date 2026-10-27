# S8 · Predictive drain advisor: reading notes and method (not built, not run)

Status: **research notes only**. No dataset was downloaded (PLAN question 7 needs your separate OK) and no replay tool was written. This is the stretch item the plan said to cut first.

## The idea in plain words
When the error reports from a GPU get worse in a recognisable way, an operator may prefer to move the work away ("drain" the node) before the part fails. An advisor would read the reports the BMC already collects (CPER records, counts per type and time) and say "consider draining this node". It would advise a person; it would not act.

## What public work says (as listed by the scout in PLAN section 4; figures are the sources' own, copied from our scout notes and **not re-checked by us in this session**: re-read the papers before quoting)
- GPU resilience study on a large production cluster (arXiv 2503.11901): measures how often GPU errors occur and what they cost; evidence that error history is informative.
- ByteDance failure-prediction work (SYSTOR 2023): precision reported between 46.3 % and 85.4 % depending on the setting. That spread alone says a drain advisor is a hint with many false alarms, not a verdict.
- Titan supercomputer GPU data (SC20): public failure data; the repository carries no licence file, so reuse of the data is unclear.
- Meta RSC (arXiv 2410.21680): operational numbers; a secondary figure was weak in our scout notes.
- AcmeTrace (CC BY 4.0): failure times and DCGM logs; the only candidate whose licence is clear.

## Method we would follow if you allow it
1. Take AcmeTrace (CC BY 4.0) only after your OK to download; record it in `docs/clean-room.md` with date and licence.
2. Turn its failure log into a time series per node: error counts in windows (1 h, 6 h, 24 h), by type.
3. Replay offline in time order: at each step the advisor sees only the past. Rule-based first (counts above a threshold in a window), then a simple logistic model; no deep model.
4. Report precision, recall and the lead time before failure with a confidence interval, next to the sources' own numbers, with a sentence on how the data differ from an AMD-GPU rack with CPER records (they do).
5. Wire the advisor's output into the Coordinator only as a *recommendation* (`drain-advised`), never as an action, and never without a held-out test.

## What we claim
Nothing beyond what the papers report. We did not run a predictor; no number in this note is ours.
