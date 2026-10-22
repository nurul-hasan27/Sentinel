# Block · lifecycle/reset-path
Status: prototype · Features: L2, L3 · Since: P07a · Emulated device, design demonstration

## In plain words
A stored firmware image must only start after the Safety Coordinator has said yes and handed the device a signed, single-use permit. This block restarts the device by routes that skip that step, and checks the stored image stays put. Like switching the power off and on in a ward: the lights come back, but the new records system does not start without the duty manager's signed card.

## What happens inside
1. The story has stored a firmware image (staged update) and the device still runs the old one.
2. The block restarts the device: `gpio-forced` (root on the BMC drives the reset line directly, the Coordinator is not asked) or `power-cycle` (a restart that does not come from the BMC at all).
3. The device checks for a valid permit at start-up. None: it boots the old firmware, keeps the stored image waiting and reports `permit-missing`. With a damaged running bank and an image nobody allowed it reports `heal-refused` and goes to recovery mode.

## Parameters
`path` (gpio-forced, power-cycle), `expect` (`stays` default, `recovery`, `switches`), `wait_s`.

## Requires / provides
Requires `update.started`; provides `reset.tried`.

## Engineering detail
`emulators/accelerator/banks.py` (`receive_permit`, `boot`, permit policy), `permit.py` (format and checks), BMC `lifecycle.sh` (`permit_for`), Coordinator `IssuePermit`. docs/adr/0035-activation-permit.md, docs/security/reset-paths.md (P4, P6, P10).
**Limits:** a design demonstration inside a pretend device; a real vendor device needs its own policy and the board design decides who owns the reset wiring. The Coordinator's signing key is a file on the BMC that root can read, so root can obtain permits the Coordinator would refuse (threat-model T10).

## Reused vs new code
libgpiod tools (reused). New: the permit, the device policy, the block.

## How it is verified
Stories E31a (forced reset line), E31b (power cycle), E31c (BMC reboot), E31d (damaged running bank), each followed by the normal permitted activation as a positive control.
