# P07h · 03 Novelty (R1, draft for Nurul's review)
Plain English: is any part of this new? Honest answer from the reading so far: **no part is new**; a combination might be worth showing.

- **Already exists:** capability bits and time estimates (DSP0267, NVMe, CXL, devlink), copy/arm/activate separation (OCP GPU), dual banks, runtime patching with a pause, core-only reset keeping state, drain and migration, dual control planes, state-transfer research.
- **Seems missing in what we searched** (absence of evidence, not proof): (1) the OpenBMC update agent does not use self-contained activation, modification bits, estimated time or GetStatus after activation; (2) no public work found that measures dark time per plane (component, control, monitoring) during a PLDM activation and gates it with attestation, a health window and rollback; (3) DSP0267 and MCTP define no hand-over or lane-failover semantics.
- **What we could honestly contribute:** an open, reproducible measurement method and an emulator-based orchestration (BMC-decided, gated, measured) using standard PLDM bits. That is integration and measurement work, not a new mechanism.
- **Not claimed:** zero-dark device activation. Nothing new from us there, and it needs real hardware.
- **Caveat:** the sources were read by scouts and not all opened by the lead; R2 re-checks the ones that decide a ranking. Patents were not used.
