# Block · shield/posture
Status: built · Features: H4, H5 · Since: P06

## In plain words
Ten yes/no questions about how well the BMC is locked down: is IPMI-over-network off, must the factory password be changed, are firmware signatures checked, is any unexpected door open, are strangers refused, and so on. Each question has a weight, the evidence from the BMC itself and a public source. The weighted answers add up to a score out of 100. It is our checklist, mapped to public guidance. It is not a certification and not a standard. Emulated, not real hardware.

## What happens inside (step by step)
1. Live facts: BMC socket table (SSH), Redfish NetworkProtocol and AccountService, five management pages requested without a login.
2. Static facts: the exported image files are scanned (signing key, baked keys, factory password state).
3. Ten items are evaluated; an unknown fact fails its item.
```mermaid
flowchart LR
  L[live facts] --> E[ten items + weights]
  S[image scan] --> E
  E --> R[score + evidence + source per item]
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| image | default, hardened | default | which exported image to scan |
| min_score / max_score | integer | 0 / 100 | the range the story requires |
| expect_failed | string | "" | the exact items expected to fail (comma separated) |

## Requires / provides
Requires `bmc.running` (SSH open). Provides `posture.scored`.

## Engineering detail
`orchestrator/sentinel/shield/posture.py`: ITEMS (id, weight, kind public|ours, source, question), `evaluate(facts)`, `score`. "public" means the recommendation category is named in the cited public document; the documents' own item numbers are not claimed. "ours" items are Sentinel rules and say so. The report is written to the run folder (`posture.txt`).

## Reused vs new code
Sources: CISA/NSA "Harden Baseboard Management Controllers" information sheet (2023-06-14), NIST SP 800-193, OpenBMC security docs, DMTF Redfish. No CIS, OCP or DMTF BMC posture standard was found (UNVERIFIED). Scoring and checks are new.

## How it is verified
`blocks/shield/posture/tests`, `orchestrator/tests/test_shield_posture.py` (weights sum to 100, each bad fact costs its weight, unknown fails), story E17.

## Known limits
Ten items are a thin slice of hardening. Signature enforcement is proven by story E18, not inferred from the installed key. Weights are our judgement.

## History
LOG.md (P06).
