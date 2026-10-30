# Block · trust/tpm-key-check
Status: prototype · Features: C3, T3 · Since: P09 · **emulated TPM (swtpm), not a real chip; emulated BMC, not real hardware**

## In plain words
The evidence ledger is signed with a key. Until now the key was a file on the BMC. This block moves it into a pretend TPM chip: the file disappears and the same key is used after every restart, so the old ledger still verifies. Then it clears or removes the chip and checks that the Coordinator **refuses to sign, writes down why, and keeps a hold open**, and never quietly makes a new key.

## What happens inside
`enable`: writes `/etc/sentinel/keystore.conf` (`mode=tpm`), registers QEMU's swtpm device (`sentinel-tpm-attach`), restarts the Coordinator; the key store seals the existing seed with `sentinel-keyseal` (tpm2-tools: primary key from the TPM owner seed, sealed data object, two blob files), reads it back, removes the clear file. `restart`: opens the sealed seed. `tpm-clear`: `tpm2_clear` changes the owner seed, so the blob cannot load. `tpm-removed`: the i2c device is deleted. Both end in key source `none`, a `PublicKey` answered from `ledger.pub` (the public half the Coordinator wrote beside the ledger; key source stays `none`), a `ledger_key_unavailable` entry and the hold `ledger-key-unavailable`; the leak response still works (checked in story E42).

## Honest limits
The key is in the Coordinator's memory while it runs: this protects the key **at rest** (a copied flash image, a copied key file), not from a running root process. swtpm cannot do Ed25519 (libtpms ships it switched off), so the TPM seals the seed instead of signing (ADR 0046). The emulated TPM has no secure storage of its own: its state is a folder on the Mac.

## Requires / provides
Requires `bmc.running` (boot with `tpm: true`); provides `key.checked`.

## How it is verified
Unit tests in `tests/` (fake bench); C++ key store tests (9); story E42 on the s17 image.
