# Block · scale/peer-pair
Status: prototype · Features: A2 · Since: P08 · **EMULATED, not IBM's RBMC**

## In plain words
Starts two emulated BMCs as a pair, like a pilot and a co-pilot. One is told it is in charge (Active), the other waits (Passive). They ask each other every second "are you there, and who is in charge?", and the one waiting keeps a checked copy of the other's evidence ledger, so that it can keep the safety holds if it has to take over.

## What happens inside
Starts QEMU instances `active` and `passive` (default 1 and 2) with an image that has `sentinel-peer` (image s13 or later), writes `/etc/sentinel/peer.conf` on each (id, role, partner address `10.0.2.2:<8100+n>`, timings), deletes old pair state and starts the service. It then reads `/peer/state` on the forwarded ports until one BMC is Active, the other Passive, and the Passive's ledger copy has caught up. Logic of the service: `daemons/sentinel-peer` (state machine, ledger copy, tests); decision record: `docs/adr/0041-peer-failover-prototype.md`.

## Honest limits
Prototype of a backup-BMC design that uses the merged OpenBMC interface names (`State.BMC.Redundancy`, `Control.Failover`); no code from IBM's unmerged RBMC. The link between the BMCs is HTTP through the bench host (not a dedicated link), unauthenticated, plain text. The copy is checked as an unbroken hash chain, not against signed checkpoints. Both BMCs boot on one Mac CPU (about 200 s to Redfish together).

## Requires / provides
Requires nothing; provides `peer.pair`, `bmc.running`, `satellite.up`.

## How it is verified
Stories E25 and E25b; unit tests in `tests/` and the C++ tests of `sentinel-peer`.
