# Block · lifecycle/standby-first-update
Status: prototype · Features: L7, A2 · Since: P09 · **emulated: a relaunch with another image file stands in for a BMC update**

## In plain words
With two BMCs the safe order of a BMC update is: update the one that is **not** in charge, check it is healthy and has caught up with the other's evidence, and only then let the first one go. This block does the first half: the waiting BMC is switched to a new firmware image and must rejoin as the waiting partner holding a checked copy of the partner's ledger. Story E39b does the rest (takeover with the hold kept, then update of the former active).

## What happens inside
The instance's emulator is ended and started again with the other image file (nothing is kept between starts in this emulator, which also shows that the new BMC rebuilds its copy from the partner), `/etc/sentinel/peer.conf` is written as passive, `sentinel-peer` is restarted, and `/peer/state` of both is polled until role and copy size are right. `/etc/os-release` VERSION_ID is read before and after.

## Honest limits
This is **not** the real BMC update: no upload, no signature check, no dual-flash switch, no real update manager (P07a H1 and decision D-014 say the same). The pair uses the bench network. Upstream defines no update order for redundant BMCs (design 70233 only requires matching versions); this flow is ours.

## Requires / provides
Requires `peer.pair`; provides `standby.updated`.

## How it is verified
Unit tests here; story E39b.
