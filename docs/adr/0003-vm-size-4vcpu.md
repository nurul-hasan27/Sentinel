# ADR 0003 · Cloud VM size (quota-driven)
Date: 2026-10-19 · Phase: P00 · Status: accepted

## Context
Azure for Students allows 6 regional vCPUs, 4 per VM family, v5 families 0; only 5 regions permitted.
## Options considered
1. Request a quota increase (slow, unlikely on Students).
2. Standard_D4s_v4 (4 vCPU / 16 GB) in centralindia.
## Decision
Option 2.
## Consequences
First image build took 545 min (9.1 h, ≈ $1.9). Later builds reuse sstate.
## Evidence and links
docs/DECISIONS-FOR-MANAGER.md D-005, docs/COST-LEDGER.md, evidence/P00/env.json
