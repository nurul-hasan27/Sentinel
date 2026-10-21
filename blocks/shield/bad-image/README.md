# Block · shield/bad-image
Status: built · Features: H6 · Since: P06

## In plain words
Hands the BMC a small test firmware package that is either good or broken in one specific way, and checks whether the BMC takes it in or refuses it, and whether it stays healthy afterwards. Like handing the night guard a sealed parcel that is intact, torn, tampered with, unsealed or sealed with someone else's stamp. The packages are tiny test files, not firmware; nothing is flashed and nothing is activated. Emulated, not real hardware.

## What happens inside (step by step)
1. operator → update-service: the package is built (`shield/packages.py`) and posted as a staged update for the BMC (apply time "OnReset", so it is never applied).
2. update-service → image-verifier: the BMC's update manager unpacks it, reads the manifest, checks signatures when verification is on.
3. The block reads the outcome: an upload error, no new firmware entry, or a new entry whose activation state is Failed means refused; Active or Ready means accepted. It then checks that Redfish still answers and the update service is still running.
```mermaid
sequenceDiagram
  participant O as Operator
  participant U as UpdateService (bmcweb)
  participant M as Software manager
  O->>U: POST package (staged only)
  U->>M: StartUpdate
  M->>M: unpack, manifest, signature check
  M-->>U: accepted (new entry) or refused
  O->>U: GET FirmwareInventory, health
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| form | good, truncated, bitflip, unsigned, wrongkey, garbage-manifest | bitflip | which package |
| expect | accepted, refused | refused | what the story requires |
| wait_s | integer | 25 | how long to wait for the new entry |

## Requires / provides
Requires `bmc.running` (on the hardened image after `shield/first-login`). Provides `image.offered`.

## Engineering detail
Forms: good = signed with the bench test key; truncated = cut in half; bitflip = one bit of the image flipped after signing; unsigned = no `.sig` files; wrongkey = signed with the public "insecure" upstream key (its private half is a public file) and carrying its public half; garbage-manifest = unreadable manifest. Stock OpenBMC does not check signatures at all in the default Yocto build and, even when enabled, stops activation only in field mode (`bmc/activation.cpp`), which this image cannot enter. The hardened variant therefore enables verification **and** carries a one-hunk patch (`patches/phosphor-bmc-code-mgmt/0001`) that refuses a failed signature. Evidence of the advisory behaviour without the patch: `evidence/P06/signature-advisory.txt`.

## Reused vs new code
Reuse: the update manager's own verification and Redfish UpdateService. New: package builder, the check, the one-hunk patch.

## How it is verified
`blocks/shield/bad-image/tests`, stories E18 (default and hardened).

## Known limits
Package contents are not real firmware; staging only. At most two uploads per boot in the stories: three BMC-image uploads in a row aborted the update manager on our image (private finding, not analysed). Oversized packages are not tested.

## History
LOG.md (P06): the signature check turned out to be advisory; the update manager abort.
