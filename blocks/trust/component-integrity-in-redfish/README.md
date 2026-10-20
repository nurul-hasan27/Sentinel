# Block · trust/component-integrity-in-redfish
Status: prototype (carries an unmerged upstream change) · Features: T6 · Since: P04 · Emulated, not real hardware

## In plain words
Looks for the attached device in the BMC's standard "component integrity" pages and shows what they say about its identity check. Like looking for a visitor in the building's official register. This part is a prototype: the web page comes from an upstream change still under review.

## What happens inside (step by step)
1. `GET /redfish/v1/ComponentIntegrity` (bmcweb change 88828, patchset 15, carried as `patches/bmcweb/0002`).
2. For every member, read the SPDM identity-authentication status.
3. Report honestly: an empty collection is shown as "prototype: empty", not hidden (set `require: true` to make it a failure).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| require | bool | false | fail if no entry exists |
| expect_status | str | "" | a status that must be among the entries |

## Requires / provides
Requires `verdict.read`; provides `redfish.integrity`.

## Engineering detail
bmcweb builds the entries from D-Bus objects with the `authenticating` association to an inventory item. The carried spdmd does not publish that association (the 88828 commit message says so); closing that gap needs a small spdmd change or an upstream one.

## Reused vs new code
Reuses bmcweb 88828 unchanged. Nothing new except this check.

## How it is verified
Live E06 (see VERIFY.md for what the image actually returned).

## Known limits
Prototype. Do not read an empty collection as a failure of attestation: the verdicts are in the ledger and in the Coordinator.

## History
See docs/phases/P04-trust/LOG.md.
