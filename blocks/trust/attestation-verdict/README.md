# Block · trust/attestation-verdict
Status: built · Features: T1, T4, T5 · Since: P04 · Emulated, not real hardware

## In plain words
Asks the BMC what it concluded about an attached device — trusted, rejected or quarantined — shows the reason in plain words, and works out from the real wire traffic **at which step** the device was stopped. Like asking the guard whether the visitor got in and at which checkpoint they were turned away.

## What happens inside (step by step)
1. spdmd (the BMC's SPDM daemon) verifies the device: certificate chain against the provisioned anchor, then the CHALLENGE. Its D-Bus object reports `ResponderVerificationStatus` = Success or Failed.
2. The Coordinator watches that status. On Success it fetches the signed measurements with a fresh nonce, compares them with the signed reference values, applies the attestation rules, writes `attestation_received`, `verdict` and (if needed) `hold_set` into the evidence ledger.
3. This block reads those ledger entries, emits one trace event per verdict (probe `ssh`, with ledger index and hash), and takes the failed step from spdmd's own journal lines (wire traffic only as a fallback). The ledger itself does not yet carry the failed step (backlog).

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| expect_verdict | enum | "" | trusted / rejected / quarantine, or `none` = the BMC reached no verdict |
| expect_failed_step | enum | "" | GET_CERTIFICATE or CHALLENGE |
| expect_mismatched | str | "" | comma list of measurement block indexes that must be named |
| expect_count | int | 1 | how many verdicts to wait for (two devices = 2) |
| expect_verdicts | str | "" | comma list in endpoint order, e.g. `trusted,rejected` for two devices |
| expect_max_trusted | int | -1 | at most this many devices may be trusted (the buggy build must not verify both) |
| expect_verdict_set | str | "" | the same list in any order (boot order decides which device is reached first) |
| journal_contains | str | "" | a line that must appear in the BMC journal (used for the EADDRINUSE proof) |
| wait_s | int | 60 | how long to wait |

## Requires / provides
Requires `device.attached`; provides `verdict.read`.

## Engineering detail
Ledger entry shapes: `attestation_received {device, identity, measurements, blocks, mismatched_blocks, refvals_sha256}`, `verdict {kind: attestation, rule, recommendation, text, about, device}`. The "failed step" is a derived fact from `bench._spdm_seen`, not something the BMC reports.

## Reused vs new code
Uses libspdm results via spdmd's carried code; the appraisal (rules, reference values, quarantine hold) is new Coordinator code (ADR 0012, 0017).

## How it is verified
C++ tests of the appraisal (14), live stories E06–E11, and the bug-vs-fix run on the unfixed image (`expect_verdict: none`).

## Known limits
The failed-step derivation assumes one device per lane. The carried `SPDMGetSignedMeasurements` asks libspdm for measurements without a signature request (a finding in LOG.md), so measurements are compared but their freshness proof is weaker than the CHALLENGE's.

## History
See docs/phases/P04-trust/LOG.md.
