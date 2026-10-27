# Block · scale/failover-check
Status: prototype · Features: A2 · Since: P08 · **EMULATED, not IBM's RBMC**

## In plain words
After the BMC in charge was killed or frozen, this watches its partner. When does it warn that it will take over? When is it in charge? Is the leak hold that was open still open on it, and does its own ledger say where the hold came from? In the split-brain variant the frozen BMC is woken up, and the block measures how fast it steps down and for how long both claimed to be in charge.

## What happens inside
Polls the partner's `/peer/state` every 0.5 s from the moment the bench stopped the old BMC (`Satellite.stopped_at`): first `imminent`, first `role=active`. Then reads `Holds` through the Coordinator and counts `peer_takeover` and `hold_inherited` lines in the new BMC's ledger. With `resume_old` it resumes the frozen BMC (QMP `cont`) and polls both states until the old one says passive, adding up the time both said active. Checks: takeover at most 20 s, warning before takeover, hold open (100 %), entries present, step-down at most 10 s, both-active at most 10 s.

## Honest limits
Times come from the bench's clock and a 0.5 s poll (plus the call time, up to about 1 s on a loaded Mac), so "0.0 s both active" means "not seen at this resolution". A frozen emulated BMC is a clean total stop. Takeover is by silence only: a BMC that answers but is broken is not handled, and a network split between two healthy BMCs is not tested (both would be Active until they can talk again; the higher epoch wins then).

## Requires / provides
Requires `peer.pair`; provides `failover.checked`.

## How it is verified
Stories E25 (kill) and E25b (freeze and wake); unit tests in `tests/`.
