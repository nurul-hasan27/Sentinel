# ADR 0010 · Carry a local fix for a pldmd crash on malformed PDR answers
Date: 2026-10-20 · Phase: P02 · Status: accepted

## Context
A device answering GetPDR with a zero-length record crashed pldmd (SIGSEGV) in `Terminus::parseTerminusPDRs`. Our demo emulator hit it by accident.
## Options considered
1. Only avoid it in our emulator (hides a real bug; the demo system would no longer exercise it).
2. Patch pldm locally via meta-sentinel and report upstream (chosen).
## Decision
Two bounds checks (patches/pldm/0001-…). Keep an emulator switch (`SENTINEL_PDR_MODE=empty`) to reproduce the old behaviour for the before/after test. Details stay in private notes until the OpenBMC security team agrees to disclosure.
## Consequences
Our image diverges from upstream pldm by one patch until upstream fixes it; `Upstream-Status: Pending`. Manager-safe wording: "found and fixed a robustness bug in the PLDM daemon; reported upstream".
## Evidence and links
evidence/P02/pldm-fix-BEFORE.txt, pldm-fix-AFTER.txt, evidence/P02/after-pldm-fix/, LOG 2026-10-20.
