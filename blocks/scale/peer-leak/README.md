# Block · scale/peer-leak
Status: prototype · Features: A2, C5 · Since: P08 · **emulated, not real hardware**

## In plain words
Gives a leak report to one chosen BMC of the pair and times how fast it answers with its safety response (close the valve, set a hold, ask for power-off). Optionally waits until the partner's copy of the ledger contains the hold. The cooling-unit simulator is not part of this story, so the valve step is reported as failed and escalated; that is the expected recorded outcome here.

## What happens inside
Calls `Sentinel.Coordinator1.ReportFacility(kind, name, level, state)` on the chosen BMC over SSH (busctl), measures the call's duration, reads `Holds`, and (with `wait_copied`) polls the partner's `/peer/state` until its ledger copy covers this BMC's ledger. `max_answer_s` (0 = no limit) turns the answer time into a check; the first leak in the stories has no limit because a booting emulated BMC under load can take 10 s or more.

## Honest limits
The answer time is the busctl call as seen from the Mac, so it includes SSH and Mac load. Only the leak path is exercised, not other facility kinds.

## Requires / provides
Requires nothing; provides `leak.reported`.

## How it is verified
Stories E25 and E25b; unit tests in `tests/`.
