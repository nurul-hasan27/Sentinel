# ADR 0051 · CVE triage and OpenVEX statements from the booted image
Date: 2026-10-31 · Phase: P09 · Status: accepted (prototype)

## Context
Plan B5: scan the image SBOM for public CVEs and say, per serious one, whether we are hit. Clean room: public CVE data only.

## Decision
- Scanner: Bootlin `sbom-cve-check` (reuse) on the s17 SBOM taken from the VM's last build: 175 findings, 71 with CVSS 7 or more.
- Triage of the 71 uses only facts the booted s17 image showed (`evidence/P09/vex/probe-links.out`, `probe-absent.out`; lists in probe-links.out are cut at 40 entries): which programs link which library, which programs exist, whether a config line exists. `bench/vex-build.py` writes the statements.
- `not_affected` only with a reason from the probe (component absent, backend absent, config absent). `fixed` only when the advisory's fix version is older than ours. Everything else in range is `affected`, with no claim about reachability. One is `under_investigation` (Cereal).
- Two scanner mistakes were corrected: tpm2-tools 5.7 against "before 5.7", and curl 7.65 (empty range).

## Alternatives
Code audit of every library use: too slow for this phase; stated as not done.

## Consequences
Result after review: 41 affected, 12 fixed, 16 not_affected, 2 under_investigation (70 distinct CVEs; CVE-2026-53613 is listed for two packages). Statements about 'only X links it' were removed because the probe lists were truncated. Not done: the other 104 findings (CVSS below 7); default-vs-hardened SBOM not confirmed; reachability not tested. lrzsz should be removed from the image (not needed).
