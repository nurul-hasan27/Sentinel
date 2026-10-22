# ADR 0037 · The evidence ledger is copied off the BMC and checkpoints are witnessed (key custody stays a stand-in)
Date: 2026-10-22 · Phase: P07a · Status: accepted (P07a plan approved by Nurul 2026-10-22; TPM only as a time-boxed stretch)

## Context
Exit criterion 4 of the P07 review: the ledger and its signing key are files on the BMC. Whoever gets root can delete both and write a fresh, valid history, or cut off the tail; only a copy kept on the Mac after a manual verify (P03's "witness file") would show it, and only when someone looked.

## Options considered
1. Nothing better than the manual verify. Rejected: it relies on a person remembering to look.
2. Send full ledger lines plus a signed checkpoint to an independent store every few seconds; the store keeps its own copy, checks consistency, cosigns, and raises alarms. **Chosen** (formats from C2SP: signed note, tlog-checkpoint, witness cosigning; Merkle roots per RFC 9162, already in the ledger). Simple, offline-verifiable, no new daemon on the BMC (a timer inside the Coordinator).
3. Consistency proofs only (no full copy). Smaller messages, but then the witness cannot show the lost history. Rejected for the prototype.
4. A TPM-held signing key. Stretch; see "Key custody".

## Decision
- The Coordinator (every `interval_s`, default 10 s, config `/etc/sentinel/witness.conf`, re-read every round) asks the witness for its size, sends up to 500 missing lines and a signed note for exactly what the witness will then hold (`Ledger::signedNoteFor`, no new ledger entry per round). It writes a ledger entry only when its relation to the witness changes (reachable, unreachable, alarm), so the ledger does not grow by itself.
- **Witness** (emulator, Python, `emulators/witness`): pins the ledger public key; accepts a submission only if the signature verifies, the lines continue its copy (index, previous hash, own hash), and the signed root equals the root of its copy plus the new lines. Everything else is an alarm that **stays until a person acknowledges it**: `rollback` (the ledger is now shorter: deleted, recreated, tail cut), `history-rewritten` (same size, different history), `bad-signature` (another key, or a new key after the old one was deleted), `chain-break`, `root-mismatch`, `bad-form`. **Silence** is its own self-clearing warning, not tampering, so a reboot or a stopped Coordinator does not cry wolf. It cosigns accepted notes with its own key.
- Wire protocol: HTTP/1.1, JSON, plain text on the bench network (public, already-signed data only).
- **Key custody (S4 second half):** the ledger key is still a file (`/var/lib/sentinel/ledger.key`, mode 0600). The signing calls already go through a small function interface (`std::function<Bytes(const Bytes&)>` for permits, the `Ed25519Key` object for the ledger), which is the seam where a TPM-backed signer would plug in. A TPM backend (swtpm + tpm-tis-i2c, a kernel and device-tree change, TPM userspace in the image) was the time-boxed stretch, task 7: **not achieved** (VERIFY.md). A further obstacle found: TPM 2.0 chips normally sign ECDSA or RSA, while the ledger and the C2SP checkpoints use Ed25519, so a TPM backend would also need a different signature format.

## Consequences
- Tests: C++ client (9), Python witness (14), C++ client against the real Python witness over HTTP (7, including deleted ledger, cut tail, new key, rehashed rewrite, unreachable witness), parser fuzz, story E33.
- **Limits, in every report:** the witness is an emulator on the same Mac as the bench, not an independent machine with its own custody; a determined root on the BMC can still sign a *consistent alternative future* with the key it can read (the witness would then see a rewrite or a fork, and sees nothing wrong with a forward-only lie about new events); the alarms are only as good as the person who reads them; plain HTTP; the BMC trusts the witness's answers only for its own reporting.
- Out of scope here: authenticating the witness to the BMC, a second witness, and publishing the roots publicly.
