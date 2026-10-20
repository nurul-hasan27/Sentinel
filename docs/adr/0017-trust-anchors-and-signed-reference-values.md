# ADR 0017 · Provisioned trust anchors and signed reference values; CoRIM handled off the BMC
Date: 2026-10-21 · Phase: P04 · Status: accepted

## Context
libspdm checks a device's certificate chain against a root only if a root was provisioned; otherwise any self-consistent chain passes (trust on first use). Known-good firmware values come as a CoRIM (IETF) but a Go/Rust CoRIM toolchain does not belong on a 64 MB BMC.
## Options considered
1. Parse CoRIM (CBOR/COSE) on the BMC (new dependency, flash, risk).
2. Accept whatever the device reports (no appraisal).
3. Host-side CoRIM with Veraison `cocli`, compiled into a small signed JSON the BMC verifies (chosen).
## Decision
Anchors: every `*.der` in `/etc/sentinel/trust/anchors` is handed to libspdm as a peer root; the directory existing with no usable anchor makes spdmd refuse to talk (fail closed). A missing directory keeps the stock behaviour, so fail-closed holds only while the directory is part of the image. Reference values: `sentinel corim create|compile` builds a signed CoRIM with `cocli`, verifies it, and writes `refvals.json` (format `sentinel.refvals/v1`), signed with the BMC provisioning key (Ed25519, same canonical JSON as the ledger). The Coordinator loads it at start, refuses a file whose signature does not verify (all devices then end up quarantined: "no reference"), and appraises with JSON rules (identity × measurements → trusted / rejected / quarantine / pending, with a per-device hold).
## Consequences
The CoRIM signature is checked on the host, not on the BMC (stated limit). `cocli` 0.1.0 can only load a private-form JWK to verify, so the test host passes the issuer key file. Everything uses test keys; there is no provisioning channel, rotation or revocation. SPDM measurement blocks are compared by index (SHA-512 values).
## Evidence and links
`test_corim_refvals.py` (cross-language), `attestation_test.cpp` (12 tests incl. 30,000 corrupted measurement blobs), E06–E09.
