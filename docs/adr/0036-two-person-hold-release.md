# ADR 0036 · A safety hold is released only by signed approvals from different people in the required roles
Date: 2026-10-22 · Phase: P07a · Status: accepted (P07a plan approved by Nurul 2026-10-22; question 3 accepted: typed-name release removed; question 10 accepted: no break-glass)

## Context
Exit criterion 3 of the P07 review: the Coordinator's `Release(hold, who)` took any non-empty string as the person's identity. Anyone who could call the D-Bus method (root, any process allowed by the bus policy) could lift a leak-critical hold under any name, and the ledger then recorded that typed name as fact.

## Options considered
1. Redfish accounts and roles with the identity recorded by the service. Right in the long run; bmcweb keeps the user name inside bmcweb and the identity/audit work is open upstream (Gerrit 93412, 88948, 76959). Not built here; to be integrated when it lands.
2. Signed approvals from people whose private keys are off the BMC, checked by the Coordinator against a signed roster. **Chosen.** Small, independent of bmcweb, verifiable offline, and the ledger records key ids, not typed text.
3. A hardware two-key switch. Not emulatable.

## Decision
- **Roster** `sentinel.approvers/v1`, signed by the provisioning key: people (id, role, public key) and, per hold (exact name, or the part before ':', or "default"), the list of roles that must each be covered by a different person. Test roster: alice (safety-officer), bob (operator), carol (facility-engineer), dave (security-officer); leak-critical needs a safety-officer and a facility-engineer; device-untrusted a security-officer and an operator; everything else an operator and a safety-officer.
- **Approval (v2, after the independent review)**: Ed25519 signature by the person over a domain string and canonical JSON {bmc (this BMC's ledger public key), hold, set_at (the ledger index at which this hold was set), nonce, expires, approver}; the Coordinator refuses an approval that is valid for more than 30 minutes. A pair captured on one BMC does not work on another or after the BMC's key was replaced. **Residual:** spent nonces live in the ledger, which root can delete; a captured, unexpired pair could then be replayed on the same BMC if it also recreates the same hold at the same ledger index with the same key, within its short life. So an approval cannot be used for another hold, for a later setting of the same hold, after it expires, or twice (spent nonces are rebuilt from the ledger after a Coordinator restart).
- `ReleaseHold(hold, approvals)` replaces `Release(hold, who)`, which is removed (a negative test calls it and fails). Every outcome is a ledger entry: `hold_released` (approver ids, nonces, roster fingerprint) or `release_refused` (reason).
- The roster is read again at every call, fails closed (missing, unsigned, changed or foreign-signed roster releases nothing).
- **No break-glass in the emulator.** If the approvers are unreachable the hold stays open (safe, but stuck); the story E32 shows this ("no-approvals" form). A break-glass design (who, where, how audited) is an open hardware and operations item, because a local back door would let anyone with root or console undo the protection.
- Automatic, rule-driven release (for example cooling-degraded released when the pumps recover) is unchanged: it is the Coordinator's own rule, recorded as such, not a person.

## Consequences
- Tests: C++ (14 approval tests, plus all older hold tests now release through signed approvals), Python cross-language tests (Python signs, the C++ checker the BMC uses judges), fuzz of the roster and approval parsers, story E32.
- Blocks `core/coordinator-decision` and `trust/quarantine-check` release through the same signed path; older stories need no change.
- **Limits, in every report:** private keys, their custody, people's identity proofing and revocation of a person are not exercised; root on the BMC cannot forge approvals without the people's keys but can stop the Coordinator, replace the roster only by breaking its signature check (the provisioning key is also a file on the BMC side only as a public key); the provisioning private key in the bench is on the Mac. A stuck hold needs a documented operational procedure.
