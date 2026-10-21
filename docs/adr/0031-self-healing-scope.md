# ADR 0031 · Self-healing is limited to Sentinel's own services and files; the ledger is never repaired
Date: 2026-10-22 · Phase: P07 · Status: accepted

## Context
L6 asks for a self-healing BMC. OpenBMC already restarts failed units (systemd), moves the BMC to Quiesced and can reboot it, and has an rwfs reset, but nothing repairs a damaged configuration file or says in an evidence record that it did. A repair mechanism is also an attack surface: whatever it "repairs" can be rewritten.
## Options considered
1. Repair the BMC image from a second bank (needs a second flash bank; QEMU cannot swap banks: out of scope, ADR 0028).
2. Repair everything under /etc and /var (too broad; could erase evidence).
3. Repair only what Sentinel ships and relies on: services and `/etc/sentinel`, compared with a read-only golden copy made from the final image. (chosen)
## Decision
`sentinel-heal` (shell, every 5 s after a 60 s start-up grace): (1) units we depend on (Coordinator, pldmd, mctpd, spdmd) that are inactive or failed at two looks in a row are restarted, never ones that are starting; (2) every file under `/etc/sentinel` is compared with `/usr/share/sentinel/golden/MANIFEST.sha256`; a changed or missing file is restored from the golden copy, the Coordinator restarted, and `config_restored` written with paths and fingerprints only (no contents); (3) the accelerator's firmware version is compared with the last confirmed one and `firmware_drift` is recorded if it changed by itself. If the Coordinator is down the fact is spooled and sent when it is back. **The ledger and its key (`/var/lib/sentinel`) are never touched**: a damaged ledger is evidence and is reported by the verifier, not fixed.
## Consequences
Changing a rule file by hand on a running BMC is undone within seconds; a deliberate change needs a new image (the intended behaviour for a safety rule set; the golden copy is part of what the image signature would cover in a production build). A root compromise can still switch the healer off: this is not a defence against root. Found while building it: a healer that restarts a unit during start-up breaks the start-up (LOG.md); the grace period and the two-looks rule are the fix.
## Evidence and links
Story E23b; unit tests with stub commands; LOG.md 2026-10-22.
