# P06 · Shield (H1-H7) + carried items - REPORT

## For a manager (plain words)
This phase asked: how easy is it to get into our emulated BMC, and what is lying around? We built seven small checkers and ran them against two builds of the same system, the **default** one and a **hardened** one. Findings, in plain words: every web page refused a stranger (0 open doors out of 1,123 checks), but the default build leaves the IPMI-over-network service on (it carries a publicly known weak default, advisory CVE-2026-16141, still unfixed upstream), never asks the administrator to change the factory password, and **takes in tampered, unsigned and wrongly signed firmware packages**. The hardened build leaves IPMI out, forces a new password at first login and refuses bad packages: our ten-question checklist (mapped to public guidance, not a certification) scores 30/100 for the default and 85/100 for the hardened build. Two firmware-package readers were fuzzed for 30 minutes each (282 million inputs, no crash). A daily "recall check" lists known advisories that mention parts of the image (123, most unlikely to matter, none triaged). One honest gap remains: the three-cable failover story still fails about one run in three because the second cable (I²C) is not always discovered by the BMC.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| Route-and-privilege table read from bmcweb's source; four-visitor sweep; CI gate with a deliberately broken route | built (new over upstream data; websocket pages and authorized writes not exercised) | orchestrator/sentinel/shield, blocks/shield/probe-routes, ADR 0024 |
| IPMI door and weak-default check (no attack) | built | blocks/shield/rakp-default-key, ADR 0025 |
| First-login, exposure and posture checks (ten weighted items, public sources) | built | blocks/shield/{first-login,exposure,posture} |
| Bad firmware packages (six forms) and the hardened image variant | built; the hardened variant needs a one-hunk local code-mgmt patch (signature failure refuses activation) | blocks/shield/bad-image, meta-sentinel, patches/phosphor-bmc-code-mgmt, ADR 0023 |
| Secret scan with OpenBMC-specific rules | built in-house (gitleaks not installed) | orchestrator/sentinel/shield/secrets.py |
| Fuzzing of two package parsers | reuse (libpldm's own target, LLVM libFuzzer) + new harness for pldm's parser | bench/fuzz, ADR 0026 |
| CVE watch | reuse (Bootlin sbom-cve-check, CVE List) + new diff/state | blocks/shield/cve-watch, ADR 0027 |
| Carried: stream after restart; E01 timeout; `--set` typing; evidence-script hole | fixed (stream probe reconnects: 8/10 -> 10/10; default timeout 1.0 -> 2.0 s: 6.7 -> 1.3 unconfirmed per 1,000) | probes.py, accelerator block |
| Carried: I²C failover reliability | **not fixed** | see Known limits |

## Evidence
VERIFY.md: 13 P06 stories pass, 31 of 32 regression stories pass (the exception is the I²C story), 295 Python tests, 55 C++ tests under sanitizers, 7 gate tests, 18,834 captured packets cross-checked (0 disagreements). Files: evidence/P06, evidence/P06-regression, evidence/P06-failover, evidence/P06-e01-timeout.

## What it took
Reading before trusting paid off again, and so did measuring. (1) The plan assumed IPMI could be switched off through the web interface and that firmware signatures are enforced once switched on: neither is true on this build (the setting is read-only; the signature check only logs unless "field mode" is on, which this board cannot enter). (2) Taking IPMI out of the image broke every password change until the PAM stack was edited the way upstream's distro feature does. (3) Packages need a signature over their signatures; our first "good" package was refused. (4) The first reading of the open doors counted a loopback-only console as open. (5) An attempt to measure the timeout produced six copies of an old run because a command-line value was text, not a number: caught because the timestamps were identical, then the evidence script and the option parser were fixed. (6) While testing bad packages the update manager aborted with a memory message in some sequences: kept private. (7) I wiped four uncommitted edits with a careless command and redid them: from then on, commit before any cleanup.

## Deviations from the plan
- gitleaks not used; in-house OpenBMC-aware rules (ADR 0025). Third fuzz target cut (ADR 0026). Redfish IPMI switch replaced by stopping the units. Local code-mgmt patch (hardened). Hardened smoke subset of older stories not run (covered by its own five stories). One accepted package per boot in E18. Details in VERIFY.md.
- **Not met:** the I²C failover story should pass reliably; it does not (9 of 13 since the first bench fix, 4 of 6 before). Two fixes tried (a discovery wait; a PLDM-service restart, reverted): no reliable improvement. Narrowed cause and next step in BACKLOG (P08, hot-plug and re-discovery).

## Known limits and honest labels
Emulated, not real hardware; test certificates and a throw-away test signing key. The posture score is our checklist mapped to public guidance (CISA/NSA BMC hardening sheet, NIST SP 800-193, OpenBMC docs), not a certification; weights are our judgement. "Advisory mentions this part" is not "exploitable". The constant behind CVE-2026-16141 is shown to be present; nothing was sent to the service and no exploit detail is published. A clean fuzz run is not proof of absence. The update-manager abort is a private finding, not analysed; under D-014 nothing is reported until the manager has been asked.

## Next phase preview
P07 (Lifecycle: staged firmware update, safety gate, health window and rollback, post-update attestation, BMC self-healing). It will use this phase's finding that signature checking must be enforced, and the I²C lane work waits for P08.
