# Block · lifecycle/update-path-probe
Status: prototype · Features: L1, L2 · Since: P07a · Emulated device, test only

## In plain words
The normal way to update the accelerator asks the Safety Coordinator "may I?" before any firmware moves. This block tries the other ways to start an update, while the Coordinator would say no, and reports whether any firmware reached the device. Like trying the side doors after the front desk said "not now".

## What happens inside
1. The story first opens a hold (leak-critical) so the gate would refuse.
2. The block stores a good test package on the BMC and tries one route (`path`).
3. It reports whether the device logged `update-start` (a byte reached it), the new ledger entries and the command output.

## Parameters
`path` (item-dbus control, legacy-dbus, redfish-no-targets, redfish-targets, race-activation, no-targets-json, pldmtool-direct), `version`, `expect` (`blocked` or `reached` or empty = just report), `wait_s`.

## Requires / provides
Requires `device.attached`; provides `update.path.probed`.

## Engineering detail
Route details are kept in the private notes under decision D-014 (docs/private/update-paths.md); the tracked summary is docs/security/update-paths.md. Results are in docs/phases/P07a-closure-and-bmc-update/LOG.md in general terms.

## Reused vs new code
pldmd, bmcweb, pldmtool (reused). New: the block.

## How it is verified
Story E30a (exploratory, then E30 with `expect: blocked` after patch 0004).
