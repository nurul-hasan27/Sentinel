# Block · scale/peer-leak
Status: prototype · Features: A2 (and the leak response of C5) · Since: P08 · **EMULATED**

## In plain words
Tells one BMC of the pair "water was found" and times how long its answer takes. A critical leak opens a safety hold. When asked to, the block also waits until the partner's copy of the ledger contains the hold, so that the story can then stop the BMC in charge and check what the partner kept.

## What happens inside
Calls the Coordinator method `ReportFacility(kind, name, level, state)` on the chosen BMC through its shell, measures the call, reads the open holds (`Holds`), and (on the Active, `wait_copied`) polls the partner's `/peer/state` until `copy_size` covers this BMC's `ledger_size`.

## Honest limits
There is no cooling-unit simulator in this story, so the "close valve" step fails and is recorded and escalated; that is the expected, recorded outcome here, and the hold is set regardless. The time includes that failed step (about 2 s in the emulator).

## Requires / provides
Requires nothing; provides `leak.reported`.

## How it is verified
Stories E25 and E25b; unit tests in `tests/`.
