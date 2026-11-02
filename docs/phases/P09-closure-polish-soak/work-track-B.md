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

## Final status (2026-11-02, after Nurul set the rule to 157.41.0.0/16)
| # | Status | Result | Evidence |
|---|---|---|---|
| 27 | **done** | Real builds on the VM with buildhistory + vex (`SENTINEL_FOOTPRINT=1`); images byte-identical to s19 (4f58488f44cc) and s19-hardened (de2391055331). `observe/footprint` reads the saved files (3 tests pass, one on the real files); `bench/footprint-report.py` writes `footprint-s19.json`: default 248 packages, 113,340 KiB installed, Sentinel 2,249 KiB = 1.98 %; hardened 239 packages, 108,189 KiB, 2.08 % | evidence/P09/footprint/buildhistory-s19/{default,hardened}, footprint-s19.json |
| 23 | **done** | RAM and CPU for both variants (below); stock evb-ast2600 image built (no meta-sentinel, no TPM feature): 78,455 KiB installed vs our 113,340 KiB, a difference of **34,885 KiB** and 36 packages (this includes the TPM tools and kernel options and the Sentinel packages, not only sentinel-*); image-info IMAGESIZE 84,552 vs 122,664 KiB | footprint/buildhistory-s19/stock, footprint/idle-s19/out-{default,hardened} |
| 24 | **done** | SBOM default 530 packages, hardened 507: hardened drops 25 IPMI/time/watchdog packages and adds 2 signing ones; no package of the 71 triaged differs in presence or version. `sbom-cve-check` on both: 172 findings each, identical; nothing new vs s17 (175); only the 3 lrzsz findings gone. Triage applies to both variants | evidence/P09/vex/sbom-variants.json, variants/ |
| 31 | **done, with one open difference** | `vex.bbclass` ran (363 per-recipe files); only 2 of our 71 ids appear in it; 1 agrees (tpm2-tools fixed); **1 differs**: glibc CVE-2026-5435 is "Patched (cpe-stable-backport)" in Yocto, "affected (version in range)" in our triage; not re-triaged (needs a source check). Final triage published in docs/security/TRIAGE.md (generated by bench/vex-publish.py) | evidence/P09/vex/yocto-vex, yocto-compare.json, docs/security/TRIAGE.md |

### Idle RAM and CPU (item 23), emulated, not real hardware
Method (bench/idle-footprint.sh, run on the VM): boot in QEMU `-M ast2600-evb` 1 GB, smoke check, 600 s idle, then `/proc/meminfo`, PSS per daemon from `smaps_rollup`, three CPU readings (two `/proc/stat` reads 60 s apart). Hardened: expired factory password replaced by a throwaway test password via Redfish (HTTP 204). One boot per image.
| | default | hardened |
|---|---|---|
| MemTotal / MemAvailable kB | 1,008,412 / 874,704 | 1,008,412 / 878,176 |
| PSS kB bmcweb / pldmd / spdmd | 6,411 / 4,050 / 2,681 | 6,737 / 4,012 / 2,628 |
| PSS kB sentinel-coordinator / heal / export / mctp-a | 1,977 / 484 / 406 / 406 | 2,127 / 475 / 418 / 534 |
| PSS kB journald / rsyslogd | 3,844 / 2,364 | 3,664 / 1,776 |
| failed units | 0 | 0 |
| CPU busy % (3 readings) | 71.54, 71.47, 71.18 | 71.24, 71.49, 70.82 |
Reading: the two variants are the same within noise. The ~71 % busy is emulator time (TCG, 2 vCPUs), useful only to compare images, not a hardware CPU number.

### Mistakes and time lost
- First idle run: `qemu.sh smoke | head -1` under `pipefail` killed the script (exit 141); both runs measured nothing (~25 min). Fixed by capturing the output; the hardened image also needed the password change.
- `pkill -f qemu-system` over SSH killed my own SSH command; no harm.
- SSH was refused once more mid-run (transient), then worked.
- Old hand-written `evidence/P09/footprint/footprint.json` is left in place (the console reads it); `footprint-s19.json` and the idle files supersede it. Needs a console/report update by the coordinator.

### VM time and cost (this resume, 2026-11-02)
| What | VM h | ≈ $ |
|---|---|---|
| start, two footprint builds (≈15 min each), stock build (≈40 min), uploads, two idle runs plus one failed pair, deallocated | ≈4.0 | ≈0.76 |
Track B total including the blocked attempts: ≈4.6 h ≈ $0.9. VM state at the end: deallocated (confirmed).
