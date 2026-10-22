# Block · core/enforcement-check
Status: prototype · Features: C2 · Since: P03 follow-up · Emulated, not real hardware

## In plain words
Tries to restart the host through the BMC's standard web interface and shows whether the BMC itself refuses because the Safety Coordinator has a hold. Like pressing a lift button while the lift is out of service: the lift must refuse, not just a sign.

## What happens inside (step by step)
1. bmcweb receives `ComputerSystem.Reset` and sets the host's requested transition.
2. The patched phosphor-state-manager calls the Coordinator's `Decide("host.power_cycle")`.
3. On defer/deny it throws `Unavailable`; bmcweb answers with an error. The Coordinator writes a `decision` ledger entry either way.
4. The block checks the HTTP status and the ledger entry.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | blocked/allowed | blocked | what the story expects |

## Requires / provides
Requires `coordinator.decided`; provides `enforcement.checked`.

## Engineering detail
Patch: `patches/phosphor-state-manager/0001-sentinel-coordinator-gate.patch` (meson feature `sentinel-coordinator-gate`, enabled by `meta-sentinel/recipes-phosphor/state`). Gate points: `Host::requestedHostTransition` (anything but On/Off) and `Chassis::requestedPowerTransition(PowerCycle)`.

## Reused vs new code
Reuses phosphor-state-manager's existing pre-transition check pattern (`CHECK_FWUPDATE_BEFORE_DO_TRANSITION`). New: the Coordinator gate.

## How it is verified
E05c story on the rebuilt image (blocked while the hold is open, allowed after release); unit test with a fake bench.

## Known limits
The emulated BMC never reaches the Ready state, so after release the request is still declined by that unrelated check; the block therefore judges "allowed" by the Coordinator's ledger decision. Fails open if the Coordinator is not running (so a stopped daemon cannot lock an operator out). Only host reboot and chassis power cycle are enforced; firmware activation is enforced by the update service in P07. Other paths (IPMI raw, writing the systemd targets directly as root) are not covered. Prototype until verified live.

## History
See docs/phases/P03-error-intelligence/LOG.md.

- P07: the request is repeated while bmcweb answers 404 because the BMC's host state manager is not on the bus yet (up to 90 s); it failed 3 runs of 8 on the P07 image before, when the story's earlier steps were quick. Nothing is asked of the power manager before it exists, so repeating is safe. Any other answer is final.
