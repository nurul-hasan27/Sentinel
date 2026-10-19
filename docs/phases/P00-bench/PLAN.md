# P00 · Bench and foundations — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-19

## 1. In plain words
P00 builds the workshop: a rented Linux machine that compiles OpenBMC for the `evb-ast2600` board, boots it in an emulator, and answers a Redfish request. It also sets up the repository skeleton, the clean-room and reuse records, and a first security baseline (software bill of materials + CVE-2026-16141 check). At the end you can run one command and watch a BMC boot and reply, and every step is written down for your manager. No demo UI yet.

## 2. Scope
In scope: C1 (bench), H7 baseline (SBOM, first CVE report), H2 quick check (CVE-2026-16141).
Amendment 2026-10-20 (approved by Nurul in chat): automated CVE scan moved to P06/H7; meta-sentinel left unwired until P02 (nothing to add yet).
Out of scope: any feature code (P02+), demo system (P01), Renode.
Split (ADR draft ADR-0002): **P00a** Mac-only work (no cloud spend), **P00b** VM build and boot.

## 3. What already exists (scout report 2026-10-19; items marked UNVERIFIED must be checked in the first task)
| Need | Found | Decision | Reason |
|---|---|---|---|
| evb-ast2600 target | `meta-evb/meta-evb-aspeed/meta-evb-ast2600` in openbmc/openbmc; "no warranty" level; flow `. setup evb-ast2600; bitbake obmc-phosphor-image` | reuse as-is | no need to invent a machine |
| Prebuilt evb-ast2600 image | Not on Jenkins latest-master (UNVERIFIED for GitHub releases). romulus image exists | new (build ourselves); romulus only as a Mac QEMU smoke test | saves nothing for evb, so one real build is needed |
| Shared sstate mirror | none found (UNVERIFIED) | new; keep our own `DL_DIR`/`SSTATE_DIR` on the VM disk | later builds become incremental |
| QEMU boot | `qemu-system-arm -M ast2600-evb -drive file=…static.mtd,format=raw,if=mtd -nographic -net nic -net user,hostfwd=…` (docs/mailing list; ast2600-evb forward form UNVERIFIED) | reuse | upstream docs; Mac Homebrew support UNVERIFIED |
| CVE-2026-16141 | published 2026-09-15 (CVSS 8.1); no fix found, Gerrit/advisory not reachable by scout | integrate: check Gerrit by hand, else mitigate (IPMI-over-LAN off) | clean-room safe, public |
| Layer + SBOM | standard Yocto layer pattern; `create-spdx` (default on in Yocto, OpenBMC default UNVERIFIED) | new minimal `meta-sentinel`; reuse create-spdx | reuse Yocto |
Upstream coordination: none needed in P00.

## 4. Design
- Mac: repo, docs, git, SSH client, `az` CLI, optional Homebrew QEMU for the romulus smoke test.
- VM `sentinel-vm` (Standard_D4s_v4, 4 vCPU/16 GB/200 GB, Ubuntu 24.04, centralindia): Yocto build, QEMU, tshark later.
- Flow: Mac → GitHub (private) → VM `git pull`; build outputs stay on the VM; only `env.json`, SBOM summary and logs come back.
- BitBake caps: `BB_NUMBER_THREADS=4`, `PARALLEL_MAKE=-j 4`, 8 GB swap, build inside `tmux`.
- Fallback if Ubuntu 24.04 is rejected by Yocto: use `openbmc-build-scripts` container builder.

## 5. Blocks delivered
None (demo spine starts in P01). Tooling: `bench/setup-host.sh`, `make image|bench-up|bench-down|smoke`.

## 6. Tasks in order (one commit each)
P00a — Mac only, free
1. Repo skeleton from PHASES layout (empty dirs with README), `.gitignore` check — check: `git ls-files | head`.
2. `docs/clean-room.md` and `docs/reuse-register.md` first entries — check: rows present with links.
3. Unit-test CI stub (GitHub Actions: lint docs/shell) — check: workflow passes on push.
4. Mac QEMU smoke (optional): `brew install qemu` (~0.5 GB) and `qemu-system-arm -M help | grep ast2600`; boot romulus image — check: Redfish `/redfish/v1` returns 200 on localhost, else record "run on VM only".
P00b — VM, billed
5. `az vm create` (command in AZURE-SETUP.md), SSH config, SSH restricted to your IP — check: `ssh sentinel-vm nproc` = 4.
6. `bench/setup-host.sh` (packages, swap, tmux, DL_DIR/SSTATE_DIR) — check: script re-runs idempotently.
7. Clone openbmc, `. setup evb-ast2600`, add `meta-sentinel`, build `obmc-phosphor-image` (5–8 h expected, run overnight in tmux) — check: `.static.mtd` exists.
8. `bench/qemu-run.sh` + `make bench-up/smoke` — check: ServiceRoot HTTP 200 via port forward.
9. Record image hash in `env.json`; generate SBOM and first CVE report; CVE-2026-16141 Gerrit check — check: files in `evidence/P00/`.
10. Deallocate VM; COST-LEDGER, LOG, VERIFY, REPORT written.

## 7. Verification and acceptance
| Check | Command | Pass criterion | Evidence |
|---|---|---|---|
| Fresh-host bring-up | `bench/setup-host.sh && make image && make bench-up && make smoke` | all exit 0 | `runs/P00/…` |
| Redfish up | `curl -k https://127.0.0.1:2443/redfish/v1` | HTTP 200 + ServiceRoot JSON | evidence/P00/smoke.txt |
| Reproducibility record | `env.json` | image SHA-256, QEMU version, commit hashes | evidence/P00/env.json |
| SBOM + CVE | SPDX file + report | file exists; CVE list reviewed | evidence/P00/ |
| Cost | COST-LEDGER | total P00 spend recorded vs estimate | docs/COST-LEDGER.md |

## 8. Demo story
None (terminal only): `make bench-up && make smoke` shows boot and the first Redfish answer.

## 9. Documentation outputs
bench README, ADR-0002 (phase split), ADR-0003 (VM size/quota), clean-room entries, devlog, LOG/VERIFY/REPORT.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Ubuntu 24.04 unsupported by Yocto | medium | container builder | 1 h |
| Build OOM/slow on 4 vCPU | medium | lower threads, add swap | 1 retry |
| evb-ast2600 image won't boot in QEMU | medium | try newer QEMU / openbmc qemu fork on VM | 3 attempts |
| Credit burn from idle VM | medium | auto-shutdown 23:00 + deallocate rule | always |
| Mac QEMU lacks ast2600 | medium | run on VM only | 30 min |

## 11. Effort and cloud cost estimate
Mac work ~1 day. VM: ~8–12 compute hours total (build 5–8 h + setup + retries) ≈ 1.5–2.5 USD at ≈0.19 USD/h (estimate), disk ≈ 10–15 USD/month while it exists. Disk need ~60–100 GB (UNVERIFIED), 200 GB allocated.

## 12. Questions for Nurul
1. OK to run the long build overnight (VM on ~8 h) and rely on auto-shutdown as safety net?
2. Do you want the optional Mac QEMU smoke test (~0.5 GB install)?
3. Clean-room limits from your internship: anything specific to avoid? (needed before P02)
4. Gerrit account / CLA status (needed before the first patch, not P00).
