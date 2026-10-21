# ADR 0023 · Two image variants from one layer: `default` and `hardened`
Date: 2026-10-21 · Phase: P06 · Status: accepted

## Context
Shield stories need a before and an after. The P01-P05 regression must keep running on an unchanged image.
## Options considered
1. One image, hardening applied at run time by the bench. Hides what a real image would look like.
2. A second layer or machine. Heavy.
3. One layer, one variable `SENTINEL_VARIANT` (default | hardened) written into `conf/local.conf` by `bench/build-image.sh` (the way P04 selected SPDM variants). (chosen)
## Decision
`default` = the P05 image, **bit for bit** (rebuilt from the same layer, sha256 prefix 281d3b24bf02 both times). `hardened` adds: root's password must be changed at first login (shadow last-change = 0, the effect of `passwd --expire root`); IPMI-over-LAN not installed (the upstream switch phosphor-no-ipmi-rmcp, applied at image level so DISTRO_FEATURES does not change and nothing else rebuilds); the PAM password stack edited to match (see below); code-mgmt signature verification on, trusting only the bench's TEST public key (`bench/keys/p06-signing.pub`), plus a one-hunk patch so a failed signature refuses activation.
## Findings made while building it (each cost a rebuild)
- Dropping the IPMI package without changing the distro feature leaves `pam_ipmicheck.so` / `pam_ipmisave.so` in `/etc/pam.d/common-password`; PAM then reports "Module is unknown" and **every password change fails** (HTTP 500 on `PATCH Password`). The image step applies the same three edits as upstream's `libpam-no-ipmi-rmcp` file.
- Switching variants leaves an empty `activationdata/<other key>` directory in the sysroot, and stock `get_pubkey_type()` takes `os.listdir()[0]`. A pre-function removes empty key directories.
- Signature verification in stock code-mgmt is **advisory**: a failed check is logged (`InvalidSignature`) but the activation continues unless field mode is on, and field mode needs the BMC updater service and a u-boot environment this static-layout image does not have. Evidence: evidence/P06/signature-advisory.txt. Hence the patch (`patches/phosphor-bmc-code-mgmt/0001`), Upstream-Status Inappropriate (upstream behaviour is deliberate).
## Consequences
The hardened image refuses SSH to the expired factory password, so stories boot it with `ssh: false` and `shield/first-login` changes the password and opens the probes afterwards. Nothing is posted upstream.
## Evidence and links
LOG.md (P06), VERIFY.md, stories E16-E18.
