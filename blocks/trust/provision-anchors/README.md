# Block · trust/provision-anchors
Status: built · Features: T3, T4 · Since: P04 · Emulated, not real hardware

## In plain words
Shows what the BMC has been told to trust: the only certificate authorities it will accept, the signed list of known-good firmware fingerprints, and the key that signed that list. Like checking the guard's list of accepted badge issuers before visitors arrive.

## What happens inside (step by step)
1. Over SSH (dev only) list `/etc/sentinel/trust/anchors`, hash each file, read `provisioning.pub`.
2. Read the Coordinator's ledger for `refvals_loaded` (it loads the signed reference values at start-up and refuses a file whose signature does not verify).
3. Emit one trace event; with `expect: none` the block confirms an *unprovisioned* BMC (the "unfixed" image).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect | provisioned / none | provisioned | what the story expects |

## Requires / provides
Requires `bmc.running`; provides `trust.anchors`.

## Engineering detail
Files come from `meta-sentinel/recipes-sentinel/sentinel-trust` (test artifacts: the DMTF libspdm sample CA, signed reference values from `sentinel corim compile`, the public provisioning key). The patched spdmd (0022) hands every `*.der` to libspdm as a peer root certificate and fails closed if the directory exists but holds none.

## Reused vs new code
libspdm `LIBSPDM_DATA_PEER_PUBLIC_ROOT_CERT` reused; provisioning layout and loader new (ADR 0017).

## How it is verified
E06–E09 (fixed image) and the bug-vs-fix run on the unfixed image (`expect: none`); C++ tests of the signed-bundle loader; `test_corim_refvals.py`.

## Known limits
Provisioned at image build time with test material; no secure provisioning channel, no rotation or revocation. CoRIM signature checked on the host, not on the BMC.

## History
See docs/phases/P04-trust/LOG.md.
