# Block · core/witness-check
Status: prototype · Features: C3, L6 · Since: P07a · Emulated witness on the Mac, test keys

## In plain words
Every few seconds the BMC sends its evidence ledger and a signed checkpoint to a witness, a separate machine. This block tears pages out at the branch (deletes the ledger, cuts off its end, swaps its signing key, switches the Coordinator off) and checks that the witness, which holds its own copy, notices. A normal restart where the same ledger continues raises no alarm. Like a bank that sends a copy of every page of the ledger to head office.

## What happens inside
1. `start`: the bench starts the witness (a Python process on this machine, pinning the Coordinator's ledger key) and writes its address into `/etc/sentinel/witness.conf` on the BMC; the Coordinator reads it again every round.
2. The Coordinator sends the new ledger lines and a signed note (C2SP format, RFC 9162 Merkle root) in chunks of at most 500 lines; the witness checks the signature, the chain, the fingerprint and keeps its copy, and cosigns.
3. The attack actions run as root on the BMC. The witness raises a lasting alarm (`rollback`, `history-rewritten`, `bad-signature`, `chain-break`, `root-mismatch`) or, for plain silence, a self-clearing "silent".
4. `acknowledge` is a person clearing the alarms.

## Parameters
`action` (start, restart, stop, delete-ledger, delete-ledger-and-key, truncate, acknowledge), `expect` (`ok`, `silent`, `clear`, `tamper`, `tamper:<kind>`), `wait_s`.

## Requires / provides
Requires nothing; provides `witness.checked`.

## Engineering detail
`daemons/sentinel-coordinator/src/witness.cpp` (client), `emulators/witness/witness.py` (witness and HTTP server), `LocalBench.start_witness`, ADR 0037. **Limits:** the witness is an emulator on the same Mac as the bench, not an independent machine with its own key custody; the path is plain HTTP carrying only public, already-signed data; the ledger signing key is a file root can read, so a determined root can still sign a *consistent* alternative future, but it cannot rewrite what the witness already holds; a TPM-held key was not achieved (see the log).

## Reused vs new code
C2SP signed notes and Merkle roots (reused formats, existing code). New: the client, the witness, the alarms, the block.

## How it is verified
Story E33; C++ client tests; Python witness tests; real C++-client-to-Python-witness round trip over HTTP.
