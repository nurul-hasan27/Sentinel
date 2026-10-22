# Block · core/hold-release
Status: prototype · Features: C3, L6 · Since: P07a · Emulated bench, test keys

## In plain words
A safety hold, for example after a leak, must only be lifted by accountable people. This block tries to lift one, wrongly in several ways and then correctly. The Coordinator accepts a release only when two different people, in the roles the signed roster asks for, have each signed "I release this hold". A typed-in name, one person twice, the wrong roles, an old or expired signature or no signatures at all change nothing. Like a safe that needs two keyholders: shouting "I am the manager" opens nothing.

## What happens inside
1. The block (acting as the people on the roster, whose private keys exist only on the Mac) builds the approvals for the form chosen and sends `ReleaseHold(hold, approvals)` to the Coordinator on the BMC.
2. The Coordinator reads the roster again (signed by the provisioning key), checks every signature, the roles (each required role covered by a different person), that each signature names this hold and the ledger entry at which it was set, the expiry, and that no signature was used before.
3. On success the hold closes and the ledger entry lists the approvers' key ids; on refusal the ledger records the reason and the hold stays.

## Parameters
`hold`, `form` (valid, no-approvals, typed-name, one-approval, same-person, wrong-roles, wrong-hold, expired, reuse-last), `expect` (released or refused), `expect_reason`.

## Requires / provides
Requires nothing by itself (a hold must be open); provides `hold.release.tried`.

## Engineering detail
`daemons/sentinel-coordinator/src/approvals.cpp` (roster and checks), `Coordinator::releaseHold`, `orchestrator/sentinel/lifecycle/approvals.py` (signing), roster `meta-sentinel/recipes-sentinel/sentinel-trust/files/approvers.json`. ADR 0036. **Limits:** there is no break-glass path, so a hold whose approvers are unreachable stays open (safe but stuck; story E32 shows it); root on the BMC can stop the Coordinator but cannot forge approvals without the people's keys; the people's keys, their custody and identity proofing are an operations matter, here test keys on the Mac.

## Reused vs new code
Ed25519 (OpenSSL, cryptography). New: roster format, approval format, checker, block.

## How it is verified
Story E32; C++ tests (`approvals_test.cpp`); Python cross-language tests (`test_approvals.py`); fuzz of the roster and approval parsers.
