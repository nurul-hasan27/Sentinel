# P04 · Trust (T1–T7) + carried items — REPORT

## For a manager (plain words)
The BMC no longer treats every device it finds as genuine. A device that is attested must show a certificate from an authority the operator chose in advance, sign a fresh random challenge (so a copied certificate is useless), and report fingerprints of its firmware that match a signed list of known-good values. Failing any of these, the Safety Coordinator quarantines the device: it may not be used or updated, and every step is in the tamper-evident ledger. Shown live on the emulated bench (test certificates): a genuine device is trusted; a stolen certificate is refused at the challenge; changed firmware is quarantined; an unknown maker is refused at the certificate step; two devices work at once. On the old build the BMC never asks the device who it is, so the same forged part is simply not stopped (the Coordinator has nothing to object to). Running it also exposed three real problems in the open-source chain (an unknown maker was trusted even with an anchor, the second device could not be verified, deadlines were microseconds); each is fixed locally and proven, and nothing was posted upstream. Post-quantum signatures work on the laptop only (prototype); the Redfish "component integrity" page is still empty (prototype).

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| SPDM requester (VCA, certificate, CHALLENGE, measurements), Redfish ComponentIntegrity | reused: open Gerrit changes carried as 21 + 1 patches (ADR 0016) | patches/spdm, patches/bmcweb |
| Our fixes: no `bind()`, trust anchors, unanchored chain = failure, RTT, compile compat | new local patches (0021, 0022, 0026, 0025, 0024) | patches/spdm |
| Appraiser: reference values, rules, per-device quarantine (inside the Coordinator) | new | daemons/sentinel-coordinator, ADR 0017 |
| Reference values: CoRIM via Veraison `cocli` → signed file | reuse + new compile step | orchestrator/sentinel/corim.py |
| Pretend devices (genuine, stolen-cert, tampered-fw, unknown, silent, pqc) | reuse DMTF spdm-emu + small patches | emulators/spdm, patches/spdm-emu, ADR 0015 |
| Blocks: attach-device, provision-anchors, attestation-verdict, quarantine-check (built); component-integrity-in-redfish, pqc-device-check (prototype) | new | blocks/trust |
| Console: Bug vs fix screen, ledger Verify button | new | console |
| Carried from P03: TUI live test, trace hops, lanes start at boot | done | see VERIFY |

## Evidence
VERIFY.md and evidence/P04/final (10 runs, all pass), evidence/P04-regression (19 stories), tshark 714/714.

## What it took
The unmerged upstream stack did not compile against our pinned image (five causes), then each live run exposed one more defect (microsecond deadlines, wrong call types, an unanchored chain accepted, a dangling pointer, the second endpoint). See LOG.md; about 1.7 VM hours across 14 short builds.

## Deviations from the plan
Amendment 1 (S7 narrowed to LogEntry, E11 emulator-level, no Linux guest) and amendment 2 (no `fault/skip-challenge` block — image variants instead; extra blocks/stories; ComponentIntegrity stays prototype and empty). **Amendment 2 needs your re-approval.**

## Known limits and honest labels
Unattested devices are not blocked (only failing ones are quarantined); see VERIFY.md.
See VERIFY.md "Known limits". Emulated, not real hardware; test certificates; CoRIM checked on the laptop; no enforcement of device-quarantine by firmware update yet (P07).

## Next phase preview
P05 · Facility (leak detection, cooling unit, graded response → M2 "pitch cut"), plus the push events (SSE) moved here from P03/P04 and the latency spikes noted in LOG.
