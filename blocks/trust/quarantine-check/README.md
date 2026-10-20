# Block · trust/quarantine-check
Status: built (the answer is enforced for host reboot/power cycle; enforcement for device use and firmware activation is planned, P07) · Features: C2, T5 · Since: P04 · Emulated, not real hardware

## In plain words
Asks the Safety Coordinator whether an action on a device may go ahead. A device that failed attestation is refused; a trusted device is not. Like asking the guard whether this visitor may enter the server room.

## What happens inside (step by step)
1. Take the device name from the latest attestation verdict (or the `device` parameter).
2. Optionally release the quarantine as a named person (`release_hold`).
3. `Decide(action, {device})` on `xyz.openbmc_project.Sentinel.Coordinator1`; the Coordinator checks the action rules against the open holds (`device-untrusted:<device>`) and writes a `decision` ledger entry.
4. The answer becomes a trace event (probe `ssh`) with the ledger index.

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| action | device.use / firmware.activate | device.use | what is being asked |
| device | str | latest | which device |
| expect | allow / deny | deny | what the story expects |
| release_hold | bool | false | a person lifts the quarantine first |

## Requires / provides
Requires `verdict.read`; provides `quarantine.checked`.

## Engineering detail
Rules `quarantine-blocks-use` / `quarantine-blocks-firmware` use `when.device_hold`; hold names are `device-untrusted:<device>`; holds survive a Coordinator restart (rebuilt from the ledger).

## Reused vs new code
New (Coordinator rules extension, ADR 0012).

## How it is verified
C++ tests (`QuarantineSurvivesARestartAndCanBeReleasedByAPerson`, deny/allow per device), live stories E06–E09.

## Known limits
Nothing in the image yet *obeys* a `deny` for `device.use` or `firmware.activate` (the update service arrives in P07); the host power-cycle veto (ADR 0014) is the one enforced path. The check shows the decision and its ledger record.

## History
See docs/phases/P04-trust/LOG.md.
