# Threat model for the Sentinel lifecycle (P07a task 1)

Plain English: who could do what to our firmware update, hold and evidence system, what stops them today, what P07a adds, and what an emulator can never prove. Labels: **[fact]** checked in our code or evidence, **[reading]** from reading code, **[unknown]**. Emulated, not real hardware. Public sources only.

## What we protect
1. Only authorised firmware reaches the device (authenticity, downgrade).
2. The device only switches firmware after the Safety Coordinator said yes (activation control).
3. A safety hold (leak, rollback, untrusted device) is released only by accountable, independent people.
4. The record of what happened (ledger) and the Coordinator's signing key survive a compromised BMC, or at least the compromise becomes visible off the BMC.
5. The BMC itself can be recovered after a bad update, and keeps the plant safe while it restarts.

## Who we assume
| Actor | Can | Cannot (assumed) |
|---|---|---|
| Remote user with a low Redfish role | call Redfish routes | become root |
| Operator with a high Redfish role | start updates and release holds through the service | edit files |
| **Root on the BMC (compromised or malicious BMC software)** | anything on the BMC: stop daemons, edit files, drive GPIO, send raw MCTP, read the signing key if it is a file | reach keys held off the BMC; rewrite an off-box witness copy |
| Package author / supply chain | produce a package | sign it with the release key |
| Host-side software and other MCTP endpoints | try an in-band update or a reset through the host path | not modelled in the emulator (reset-paths P11) |
| Physical attacker | power cycle, reflash | not modelled |
Out of scope: attacks on the host OS beyond the in-band update path above, side channels, denial of service by root (root can always switch the BMC off).

## Threats, current state, P07a answer
| # | Threat | Today (P07) | P07a (demonstrated in the emulator) | What only hardware can settle |
|---|---|---|---|---|
| T1 | Unsigned or forged package is installed | package passes CRC32 only; checks happen after install [fact: P07 review] | signed release manifest checked **before RequestUpdate**, revocation, minimum version, 8 refusal forms (E30), the routes of task 3, and a freshness rule (a release list older than one already accepted is refused) | custody of the release key; root of trust for the public key on the BMC |
| T2 | Activation through a restart the gate never saw: P1b (staged label, immediate effect), P4, P5, P6 self-heal, P10 in reset-paths.md | device switches on any activating start-up, and the self-heal switches banks by itself [reading, reviewed] | gate asks the right question (F1); device-side activation permit bound to the exact image, checked again when used and discarded by a failed transfer (design demo); self-heal does not switch to an unconfirmed bank (F2); stories E31a-d for the paths the bench can drive, the others at unit level | who owns the reset wiring on the board; a real device's own policy |
| T3 | Root releases a safety hold under any typed name | free-text identity [fact] | 2-of-n signed approvals from a signed roster, bound to the hold; replay refused (E32); stuck-hold case documented, no break-glass | custody of approver keys; BMC root-of-trust; break-glass design |
| T4 | Compromised BMC deletes or rewrites the ledger and key | file ledger, file key, local witness file [fact] | signed checkpoints to an off-box witness, alarms (E33); key store interface, TPM only as stretch | key held in a TPM/secure element on the board |
| T5 | Bad BMC image leaves the BMC unreachable | no recovery test [fact] | bench-emulated A/B fallback after T = 300 s (E34, E39) | real watchdog and boot-source switch, external programmer recovery |
| T6 | Fans and pumps unwatched while the BMC restarts | Coordinator blind during restart | safe state, host-side watchdog, catch-up of missed events, measured on a model plant (E37, E38) | what real fans do during a real SoC reset **(unverified)** |
| T8 | Clock manipulation: manifest, token and approval expiry all use the BMC clock | not considered | expiry checks are kept; approvals may not be valid for more than 30 minutes and a permit's lifetime is also checked when it is used; **a clock jump backwards is NOT detected or recorded** (not implemented); a trusted time source is a hardware/operations item | a secure time source |
| T9 | Downgrade through the forced-update flag (used by rollback) | protection only in the release list | minimum version and signed rollback entries (E30); device-side downgrade policy not claimed | device vendor policy |
| T10 | Root mints activation tokens or approvals from keys it can read | key files on the BMC | **not prevented in the emulator**; ledger records every token and approval, off-box witness (S4) makes tampering visible | keys outside the BMC's reach (TPM, secure element, off-box approvers) |
| T7 | A compromise of the update manager itself (private finding, D-014) | not analysed, not reported | **not tested**; BMC image upload stays blocked until D-014 | – |
| T11 | The BMC is blind while it restarts for an update: fans, pumps and leak sensors are unwatched, and a leak that starts in the gap is not seen | not considered | preparation (rules decide, safe fan duty, host watchdog, event cursor) and catch-up from a persistent source (E37 against E38, E39) | demonstrated in the emulator against a model rack only; real fan behaviour during a reset is unverified; leak lines that are only momentary signals on the BMC's GPIO are not caught up; root can skip the preparation |

## Residual risks (written into every report)
- Root on the BMC can disable the gate, change the roster or replace a public key; P07a adds alarms and off-box evidence, not prevention. Prevention needs measured or secure boot and a hardware key store.
- The activation token is a design demo for our own pretend device, and **root can mint tokens while the key is a file** (T10).
- No key ceremony, rotation process, or approver identity proofing is exercised.
- Timing and thermal numbers are from an emulator and a model plant.
- A hold that nobody can release stays on (safe but stuck); break-glass is an open design item.

## How this is used
Task 2 to 14 each cite the threat they address. The verifier subagent reviews this page for gaps before task 3 starts.
