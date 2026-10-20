# ADR 0013 · Software signing key for the ledger, with stated limits
Date: 2026-10-20 · Phase: P03 · Status: accepted

## Context
A real deployment would sign with a key in a TPM or other hardware root of trust. The emulated BMC has none.
## Decision
An Ed25519 key generated on first start and stored on the BMC (approved by Nurul: "software key OK"). A laptop-side witness (entry hashes pinned by the first good verification) is used to detect truncation and consistent rewrites.
## Consequences
Limits, always stated with the feature: (1) someone with root on the BMC can read the key and forge a consistent ledger; (2) cutting entries after the last checkpoint is undetectable without the witness. Hardware-backed keys belong to the attestation phase. Not a claim about any vendor's product.
## Evidence and links
E27 (edit detected, exact entry named); test_ledger_verify.py truncation/witness tests.
