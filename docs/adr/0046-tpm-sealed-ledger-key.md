# ADR 0046 · The ledger signing key is sealed in a TPM, not signed inside it
Date: 2026-10-28 · Phase: P09 · Status: accepted (prototype, emulated TPM)

## Context
P07 criterion 4 wants the ledger key held in hardware. The ledger, permits and checkpoints use Ed25519. QEMU can give the BMC a TPM (`tpm-tis-i2c` on `aspeed.i2c.bus.12`, address 0x2e, swtpm backend), but libtpms (the engine of swtpm) ships EdDSA switched off (`ALG_EDDSA NO`, `ECC_CURVE_25519 NO`, scout 2026-10-28). So the TPM cannot sign Ed25519.

## Decision (owner's answer to P09 question 1: seal)
Keep Ed25519 everywhere. The 32-byte seed is **sealed** in the TPM (`tpm2_create -i`, sealed data object under a primary key made from the TPM's owner seed); two blob files in `/var/lib/sentinel/keys` are useless without that TPM. The Coordinator opens the seed into memory at start. `/etc/sentinel/keystore.conf` (`mode=tpm`) switches it on; the default stays `file`. Migration seals the existing seed (same public key, so the old ledger still verifies) and removes the clear file only after reading the blob back.
**Failure behaviour (fail closed, never a new key):** if the sealed key cannot be opened (TPM cleared, replaced, removed, not answering) the Coordinator runs without a key: the chained ledger and the leak response keep working; no permit, checkpoint or hold release is possible; it writes `ledger_key_unavailable`, opens the hold `ledger-key-unavailable` (rules defer `firmware.stage` and `firmware.activate`; a rollback stays allowed) and never creates a key by itself. A ledger that exists with no key anywhere also gives no key.

## Alternatives
- ECDSA P-256 signing inside the TPM: the key would never leave the chip, but ledger entries, permits, checkpoints and the witness format change (C2SP checkpoints expect Ed25519). Rejected for now; a real TPM that does EdDSA would be worth a new ADR.
- Seal with a PCR policy: ties the key to measured boot, which the emulator does not have; left for hardware.

## Consequences
Protects the key **at rest** (copied flash image or key file); not against a root process on a running BMC, which can read the key from the Coordinator's memory or call the signer. The emulated TPM stores its state in a folder on the Mac. The Coordinator needs the TPM before it starts: `sentinel-tpm-attach.service` (bench only) runs first. Tests: 9 key store tests, 1 rule test, block tests; live proof E42.
