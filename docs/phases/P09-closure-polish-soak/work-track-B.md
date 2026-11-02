# P09 deviation work · Track B (VM: items 23, 24, 27, 31) — record
Started 2026-11-02. Rule: a status changes only when a check ran.

## Status
| # | Status | What exists | Evidence |
|---|---|---|---|
| 27 | partly built, not run on a real build | block `observe/footprint` (block.yaml, block.py, README, 2 unit tests passing on a fixture); build switch `SENTINEL_FOOTPRINT=1` in `bench/build-image.sh` and passed through `bench/rebuild-and-fetch.sh` (adds `INHERIT += "buildhistory vex"`, `BUILDHISTORY_FEATURES = "image"`) | `pytest blocks/observe/footprint/tests -q` → 2 passed |
| 23 | blocked | nothing measured | – |
| 24 | blocked | nothing done | – |
| 31 | blocked (vex.bbclass is present in this oe-core: checked on the VM, `meta/classes*/vex.bbclass`) | build switch above also inherits vex | – |

## Blocker (2026-11-02)
- SSH to the VM refused: the NSG rule `allow-ssh-mac-build` holds 157.41.228.143/32, the Mac's address is now 157.41.229.127 (carrier-grade NAT; it changed twice in one day). Firewall changes are Nurul's. Command:
  `az network nsg rule update -g rg-sentinel --nsg-name sentinel-vmNSG -n allow-ssh-mac-build --source-address-prefixes 157.41.229.127/32`
  (A /32 can change again within the hour; a wider prefix such as the carrier's range would avoid repeats but opens SSH to more addresses: his call.)
- The first footprint build never started (rsync failed on SSH); no image was built.

## Plan once SSH works (unchanged)
1. `SENTINEL_FOOTPRINT=1 bench/rebuild-and-fetch.sh evb-ast2600-p09-s19-fp` and the hardened twin; check the image sha256 equals s19/s19-hardened (buildhistory/vex must not change the image); copy buildhistory image folder, SPDX, manifest, vex output to `evidence/P09/footprint/buildhistory-s19/{default,hardened}/`.
2. Stock image build in a separate build dir (no meta-sentinel, no tpm2) for the size delta.
3. Boot s19 and s19-hardened in QEMU on the VM (`bench/qemu.sh`, IMG=...), after boot + 10 min idle: `/proc/meminfo` MemAvailable, PSS per Sentinel daemon (smaps_rollup), idle CPU from two `/proc/stat` reads 60 s apart; three reads each; raw outputs saved.
4. SBOM diff default vs hardened (package list and versions); rerun sbom-cve-check (Mac, offline DB) on both if they differ.
5. vex.bbclass output vs our OpenVEX statements; final triage table to docs/security/.

## VM time and cost
| Date | What | VM h | ≈ $ |
|---|---|---|---|
| 2026-11-02 | started, checked tools (qemu-system-arm, vex.bbclass, buildhistory.bbclass present), build attempt failed at rsync (SSH refused after the Mac's IP changed), deallocated | ≈0.25 | ≈0.05 |

## Second attempt (2026-11-02, after Nurul set the NSG rule to 157.41.228.0/23)
- Azure CLI first failed with a DNS error (management.azure.com not resolved: a laptop network blip); it worked on retry. The VM was already running.
- The Mac's public address had moved again to 157.41.241.248, outside 157.41.228.0/23 (that range is 157.41.228.0 to 157.41.229.255). SSH: "Connection refused". Nothing was built. Deallocated (confirmed).
- The carrier address changed three times in one day (228.20 → 228.143 → 229.127 → 241.248). A /32 or a /23 will not hold. Options for Nurul, not mine to change: a wider range (more addresses may reach SSH), or the VM's own sign-in route (Azure Bastion / serial console / `az ssh vm`, which does not depend on the source address), or keep running `az network nsg rule update ... --source-address-prefixes <current Mac IP>/32` each time.

## Third attempt (2026-11-02, rule = 157.41.241.248/32, matches the Mac's ipify address)
- VM started (up 4 min); inside the VM (via `az vm run-command`, no SSH) ssh.socket active and port 22 listening. NSG rule checked: Allow, port 22, source 157.41.241.248/32.
- From the Mac: `ssh` "Connection refused" (8 retries over 2 min), `nc` "Operation timed out". Refused-and-timed-out together point to the Mac's outgoing path (carrier NAT / other address than ipify shows), not the firewall rule or sshd. Nothing built. Deallocated (confirmed). VM ≈0.15 h, ≈$0.03; Track B total ≈0.55 h ≈$0.11.
- Way around that does not depend on the source address: run Track B's VM commands through `az vm run-command` (works now, no SSH) or `az ssh vm`. Not switched without Nurul's OK.
