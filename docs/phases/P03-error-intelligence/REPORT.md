# P03 · Error intelligence, Safety Coordinator, Evidence ledger — REPORT

## For a manager (plain words)
An emulated accelerator now reports a hardware error and the BMC does something useful with it. It decodes the AMD-specific details, lists the error in its standard Redfish web interface with the original report kept byte for byte, and a new Safety Coordinator reads it. For an unrepairable memory error the Coordinator recommends draining the server and holds firmware updates until a person acknowledges. A repaired error is only logged. Every step goes into a tamper-evident ledger. A separate program checks the ledger, and when we secretly edit, delete or cut entries it names the exact entry. All of this is emulated, not real hardware. The BMC's own power manager now asks the Coordinator and refuses a host restart while a hold is open (firmware-update enforcement comes with the update service). The signing key is a software key.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| CPER-to-Redfish chain (phosphor-logging, libcper, pldm, bmcweb) | reused: unmerged upstream changes carried as patches | patches/, ADR 0011 |
| AMD GPU section decoder plugin | new, uses upstream plugin API | daemons/sentinel-cper-amd |
| Safety Coordinator (rules, holds, D-Bus) | new | daemons/sentinel-coordinator, ADR 0012 |
| Evidence ledger + signed checkpoints | new format on public standards (RFC 9162, C2SP) | same, ADR 0012/0013 |
| Independent verifier | new (Python) | orchestrator/sentinel/ledger_verify.py |
| Blocks: cper-in-redfish, coordinator-decision, ledger-verify, ledger-tamper | built | blocks/ |
| Console ledger view + `/api/runs/{id}/ledger` | built | console, server.py |

## Evidence
See VERIFY.md and evidence/P03/final/ (7 runs, all passed; tshark 154/154).

## What it took
Image build needed four attempts on the VM (libcper -Werror, a BitBake comment, two type names in our daemon), then a second small rebuild because this image exposes the raw CPER through a file-handle method rather than a property. Full detail in LOG.md. Total ≈1.55 VM h, ≈$0.30 (four short sessions).

## Deviations from the plan
Daemon glue and recipes were written before the blocks (order only). **Dropped from scope without yet being re-approved (needs Nurul):** TUI live run end to end, Playwright test and "verify" button for the console ledger view, and trace events for the processor→log-entry hop. They are in docs/BACKLOG.md under 'MUST be finished in P04' (agreed with Nurul 2026-10-20). Extra stories e05b, e27b, e27c added to cover every PLAN §7 mode.

## Known limits and honest labels
Decision engine built; enforcement built for host reboot / power cycle (ADR 0014), planned for firmware activation (P07). Software signing key: someone with root on the BMC could forge a consistent ledger; cutting entries after the last checkpoint is only caught with the laptop-side witness. Open holds survive a restart; the key file is created private. Dev SSH is used by the bench to read the ledger. Upstream patches are not yet merged upstream; nothing posted upstream. TUI live run and a Playwright test of the ledger view remain open.

## Next phase preview
P04, to be planned after your review.
