# Cloud cost ledger (Azure for Students, $100 credit)

Rule: every VM start/stop gets a line. Always `az vm deallocate` when done (a merely
shut-down VM still bills compute). Prices below are estimates until confirmed in the
Azure pricing calculator for the chosen region.

| Date | Action | VM size | Hours | Est. $ | Credit left (portal) | Why / result |
|---|---|---|---|---|---|---|
| 2026-10-19 | Planning only, nothing created | – | 0 | 0.00 | $100 | Kit installed on Mac |

Budget lines: alert at 50/80/100% of a $60 budget; cut line — if >70% of the credit is used before P05, stop builds and demo from recorded run bundles.
| 2026-10-19 10:08Z | VM created (sentinel-vm), setup-host run, openbmc cloned | D4s_v4 | running | ≈0.19/h | – | Validated: 4 vCPU, 15 GB RAM, 193 GB disk, Ubuntu 24.04.5 |
