# P02 · Signal lanes (S1–S5) — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-20

## 1. In plain words
P02 rebuilds the internship idea from public parts: a fake accelerator on your Mac sends an error report (a standard "CPER" incident record) to the BMC over a cable, the BMC receives and stores it, and every hop is shown with the real bytes decoded into fields. Then we cut the cable and the report takes the second cable with nothing lost, and we measure how long the switch took. One short cloud session rebuilds the firmware image once with everything batched; everything else runs on your Mac.

## 2. Scope
In scope: S3 (PLDM CPEREvent intake), S4 (CPER replay simulator), S5 (dual-lane failover), S1/S2 as evaluated lanes, C1 (bench wiring), plus the carry-over items owned by P02 in docs/BACKLOG.md (`wait_until`, web "Next step" button, TUI live run, wire probe, meta-sentinel wiring).
Out of scope: CPER processing into Redfish and the ledger (P03; the open upstream CPER chain is in flight, see §3, so P02 stops at `/var/cper`), real USB/I²C hardware.
Honest labels: serial lane = **built** (emulated UART); second lane = **built, labelled "second serial link"**; USB lane and I²C lane = **prototype/planned** per timebox results (ADR).

## 3. What already exists (scouts 2026-10-20; UNVERIFIED items are checked in the named task)
| Need | Found | Decision | Reason |
|---|---|---|---|
| Kernel MCTP | `MCTP, MCTP_SERIAL, MCTP_TRANSPORT_I2C/I3C/USB` already `=y` via `mctp.cfg` (distro feature `df-mctp`); boot log shows MCTP and mctp-usb | reuse, no change | `MCTP_SERIAL` itself not seen in log: confirm in task 1 |
| UART for the lane | ast2600-evb DTS enables only UART5 (console). UART1/2 are disabled | **new** tiny DTS patch (`patches/linux/`), applied via meta-sentinel | one-line `status = "okay"` (plus UART2 for lane B) |
| mctp CLI | in image (`mctp link serial /dev/ttyS0`) | reuse | |
| mctpd, pldmd, pldmtool | **not in image**; pldm uses af-mctp automatically when installed; platform-mc always compiled in | integrate via `IMAGE_INSTALL` in meta-sentinel | do NOT change DISTRO_FEATURES (would force a near-full rebuild) |
| CPER landing | pldm `platform-mc` writes `/var/cper/cper-XXXXXX` then calls CreateDump | reuse | we stop at the file (P03 owns processing) |
| CPER → Redfish chain | in flight: phosphor-logging 94825–94828/94911 and 95746 (Patrick Williams, bvanassche), pldm 94552 (J. Othayoth), bmcweb 93952, debug-collector 95105/91083, test-automation 95198 | **coordinate, don't fork** (P03) | read 95198 before building `signal/cper-stored` |
| bmcweb SSE | route compiled in; our 404 came from a plain GET (SSE needs `Accept: text/event-stream` and a privileged user) | **no rebuild**: fix our probe, add SSE probe | removes an item from the image wishlist |
| MCTP-serial framing | kernel `mctp-serial.c`; **pymctp 0.4.0** (MIT, scapy) has UART framing + control + PLDM layers | reuse pymctp; golden-bytes test vs a real kernel capture | FCS byte order unverified: task 6 |
| PLDM CPEREvent encode | libpldm `encode_platform_event_message_req` (class 0x07) but no Python binding; does not build on macOS arm64 without shims | modify pymctp (add event class 0x07, pack 4-byte CPER header); use libpldm on VM as oracle | avoids a 1–2 day macOS port |
| CPER generation | libcper `cper-generate` builds and runs on the Mac (memory, pcie, …); fields are random (`cper_rand`) | reuse for standard sections, fix the seed/timestamps | |
| AMD CPER layout | public: Linux `drivers/gpu/drm/amd/include/amd_cper.h` (MIT), `amdgpu_cper.c`, `ras/amd/fmpm.c`; libcper Gerrit 75550 (AMD, abandoned) | new AMD sample builder from public headers (clean-room) | coordinate with libcper owners before upstreaming |
| tshark | dissectors: MCTP, MCTP-control (≥4.2), PLDM (≥4.4); **no MCTP-serial framing, no PLDM class 0x07/CPER decode**; Ubuntu 24.04 has 4.2.2 (no PLDM); `brew install wireshark` 4.6.9 CLI on Mac | run tshark on the Mac; pcap as LINKTYPE_LINUX_SLL; cross-check MCTP + PLDM header fields only; **our decoder owns serial framing and CPER payload** | honest about what the cross-check covers |
| MCTP over I²C in QEMU | upstream QEMU: none. **openbmc/qemu master** has `hw/misc/mctp-i2c-responder.c` (2026-08-06) | evaluate (ADR); likely prototype on the VM only | needs the OpenBMC QEMU fork build |
| MCTP over USB | kernel host driver present; no gadget function; Mac cannot do dummy_hcd/usb-redir | document; keep lane as `planned` unless the timebox finds a path | 5–8 days if attempted |
| Failover precedent | mctpd endpoint `Recover` / `Connectivity`; `mctp route` has no multipath; no upstream failover change | integrate mctpd signals; new thin lane manager | |
Open upstream work to coordinate with: Patrick Williams (CPER design/daemon), Jayanth Othayoth (pldm CPER), Ed Tanous (libcper/bmcweb), Cédric Le Goater and Jian Zhang (QEMU MCTP I²C).

## 4. Design
- **BMC (image, one rebuild):** meta-sentinel layer wired in; kernel bbappend adding the DTS patch (UART1 for lane A, UART2 for lane B); `IMAGE_INSTALL:append = " pldm pldmtool mctpd"`; a small systemd unit + config to bring up `mctp link serial` on both UARTs and assign endpoints. No DISTRO_FEATURES change.
- **Host (Mac):** `emulators/accelerator` (Python asyncio) is an MCTP endpoint with a PLDM terminus. It answers MCTP control and the PLDM discovery commands pldmd sends (GetTID, GetPLDMTypes/Commands/Version, platform commands, SetEventReceiver response; exact set UNVERIFIED, task 8), then sends `PlatformEventMessage` with class 0x07 (CPER) built from libcper-generated or AMD-format records. It connects to QEMU through chardev sockets for UART1 and UART2.
- **Lane manager (S5):** device side: send, wait for PLDM response, retry, switch lane after N failures; BMC side: small script reacting to mctpd `Connectivity`/route state (prototype; timeboxed, falls back to device-side only, labelled).
- **Wire probe:** emulator logs every raw frame with timestamps; a decoder produces fields with byte ranges (`bytes_hex`, `fields`) into trace events; tshark cross-check on captured pcap.
- Data flow:
```mermaid
flowchart LR
  G[accelerator emulator (Mac)] -- lane A: UART1 socket --> QA[QEMU UART1] --> K1[mctp-serial ttyS0]
  G -- lane B: UART2 socket --> QB[QEMU UART2] --> K2[mctp-serial ttyS1]
  K1 --> M[mctpd + kernel MCTP] --> P[pldmd platform-mc] --> F[/var/cper/]
  K2 --> M
  G --> W[wire probe: bytes -> fields] --> T[trace.jsonl]
  M -.journal/dbus.-> T
  F -.ssh probe.-> T
```
- New nodes: `lane-b`, `emu-gpu` exists; add `cper-file` to docs/nodes.yaml.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| signal/accelerator | device | vendor (amd\|generic), primary_lane | bmc.running → device.accelerator | built |
| signal/cper-replay | stimulus | record (hbm_uncorrectable, pcie_aer, cache_corrected), count, rate_hz | device.accelerator → cper.sent | built |
| fault/cut-lane | fault | lane (a\|b) | device.accelerator → lane.cut | built |
| fault/restore-lane | fault | lane | lane.cut → lane.restored | built |
| signal/cper-stored | check | expect_count, within_s | cper.sent → cper.stored | built |
| (carry-over) `wait_until` step, web Next button | demo system | – | – | built |
Lanes labelled in manifests: lane A serial = built; lane B (second serial link) = built; USB, I²C = planned/prototype.

## 6. Tasks in order (one commit each)
**Mac-only (free)**
1. Read `.config` facts from the P00 build output and the upstream test 95198; write the meta-sentinel recipes, DTS patch, image bbappend, mctp unit/config, bblayers wiring. Check: `bash -n`, recipe lint, files reviewed; (no build yet).
2. `emulators/accelerator` skeleton: pymctp framing + control responses + PLDM discovery responders, unit tests with golden frames. Check: pytest incl. a golden frame checked against the Linux mctp-serial spec (flag 0x7e, escape 0x7d, FCS).
3. CPER builder: libcper `cper-generate` (Mac build, fixed seed) + AMD-format sample from public `amd_cper.h`; PLDM CPER event packer (class 0x07, 4-byte header, fragmentation to 64-byte MCTP packets). Check: round-trips through our decoder and libcper `cper-convert`.
4. Wire probe + decoder (frames → fields with byte ranges); pcap writer (LINKTYPE_LINUX_SLL); tshark cross-check script. Check: tshark (`brew install wireshark`, ask first) agrees on MCTP and PLDM header fields for ≥ 20 captured packets.
5. Demo carry-overs: `wait_until`, web "Next step" gate, TUI live run, SSE probe (`Accept: text/event-stream`). Check: Playwright + pytest.
6. Blocks (5) with manifests, READMEs, stories `e01-lane-a`, `e02-lane-cut`, `e03-switch-time`. Check: `sentinel validate`.
**VM session (billed; see §11) — I will announce before starting**
7. `az vm start`; `git pull`; build with meta-sentinel (kernel + pldm + mctpd + image); record build log and time. Check: new `.static.mtd`, rootfs fits the 64 MB flash.
8. Copy image to Mac; `az vm deallocate`; log cost. Check: sha256 recorded in env.json.
**Mac**
9. Boot new image on Mac QEMU with two extra UART chardevs; bring up MCTP serial link; assign endpoint; timebox 3 attempts per blocker. Check: `mctp` shows link/endpoint; pldmd discovers the emulator.
10. First report end to end: emulator → BMC → `/var/cper/*`. Check: file bytes equal the sent CPER.
11. E01: 1,000 records per lane stored. Check: count and hashes via ssh probe.
12. Lane manager + E02 (cut mid-stream, zero lost) + E03 (switch time measured, 10 runs, min/median/max).
13. Lane USB and lane I²C: 2-day timebox each, evaluate then ADR; keep as prototype/planned with reasons.
14. Verify, verifier agent, REPORT, STATUS, backlog update.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion | Evidence |
|---|---|---|---|
| Image | build log + boot | evb image boots, `ttyS0`/`ttyS1` present, pldmd and mctpd running | evidence/P02/image-*.txt |
| E01 | `sentinel run stories/e01-lane-a.yaml` | 1,000 records stored, hashes match what was sent | evidence/P02/ |
| E02 | `stories/e02-lane-cut.yaml` | cable cut mid-stream, 0 lost, 0 duplicates (or duplicates counted and explained) | evidence/P02/ |
| E03 | `stories/e03-switch-time.yaml` | switch time measured over 10 runs; reported as emulated | evidence/P02/ |
| Decoder vs tshark | `make verify P=02` | ≥ 20 packets: MCTP and PLDM header fields identical; CPER payload decoded by us and by libcper agree | evidence/P02/tshark.txt |
| Honesty | pytest + UI | lane labels show built/prototype/planned; all events have a probe; emulated banner | tests |
| Cost | COST-LEDGER | VM hours and $ vs estimate in §11 | ledger |

## 8. Demo story
`stories/e03-hbm-error-cable-cut.yaml`: "An HBM error travels hop by hop; the cable is cut; the report takes the other lane." Steps: boot → attach accelerator (AMD sample) → send report (bytes → fields → file) → cut lane A → send again (retry → switch to lane B, time shown) → stored count matches sent. Runnable with `--step`; presenter pauses with plain-language talking points.

## 9. Documentation outputs
Block READMEs (5), ADR-0007 lane strategy (serial + second serial; USB, I²C evaluation), ADR-0008 CPER sources (libcper + public AMD headers), ADR-0009 decode/cross-check scope, glossary (MCTP serial, lane, CPER section), reuse register, upstream-status notes for any patch (UART DTS), BACKLOG update (SSE removed from image wishlist), devlog.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| pldmd's terminus discovery needs commands we don't implement | high | log what pldmd asks, implement incrementally; use `pldmtool` as reference | 3 attempts / 1 day |
| mctpd + two links gives two EIDs / pldm sees two termini | medium | single EID with route swap script; device-side failover only | 1 day |
| 64 MB flash too small after adding pldm/mctpd | low-medium | drop pldmtool or trim packages | 1 retry |
| QEMU UART1 path needs extra DT/reset setup | medium | try uart2/uart3; check boot log | 3 attempts |
| pymctp framing differs from kernel (FCS byte order) | medium | fix with golden capture from the BMC | half a day |
| tshark does not decode PLDM class 0x07 | certain (verified) | cross-check MCTP + PLDM headers only; our decoder owns CPER | – |
| USB lane infeasible on Mac | high | `planned` + ADR; revisit on VM | 2 days |
| I²C lane needs the OpenBMC QEMU fork | high | `prototype` on the VM only, if at all | 2 days |
| Rebuild takes longer than estimate | medium | VM cost cap below | – |

## 11. Effort and cloud cost estimate (before anything runs)
- **Build effort:** about 8–10 working days, mostly on the Mac.
- **Cloud (single batched rebuild, tasks 7–8):** estimate 45–75 min of BitBake (kernel + libpldm + pldm + mctpd + image, warm sstate; scout estimate scaled from the 545-min full build, **unmeasured**) plus ~30 min for start, pull, parse, copy, checks → **≈ 2–3 VM hours ≈ $0.4–0.6** at ≈ $0.19/h. **Hard cap: 6 VM hours (≈ $1.2)**; if the rebuild hits 3 h I stop and ask. If a second rebuild is needed (e.g. the image won't fit or a unit is wrong) it adds ≈ 1.5–2 h (≈ $0.4); I will ask before any second session.
- Disk on VM stays as is (≈ $10–15/month while it exists; consider deleting the VM after P02 and keeping only the image; I will ask).
- **Mac:** QEMU already installed; extra `brew install wireshark` (CLI, 15 dependencies; size unverified, I will check and ask before installing); pymctp via pip (small); libcper built with meson (small).
- Everything above is an estimate; actuals go to docs/COST-LEDGER.md.

## 12. Questions for Nurul
1. Lane B: use a **second serial link (UART2)** as the failover partner, clearly labelled, because real USB/I²C lanes are not feasible on the Mac and may stay prototypes. OK?
2. OK to `brew install wireshark` (tshark) on the Mac when task 4 starts (I will tell you the size first)?
3. VM budget for P02: ≈ $0.4–0.6 expected, **hard cap $1.2** (one batched rebuild, 6 VM hours). OK?
4. USB and I²C lanes: 2-day timebox each after the serial lanes work, then stop with an ADR. OK, or skip them entirely for now?
5. Your internship clean-room limits and Gerrit/CLA status are still open (needed before anything is posted upstream, e.g. the UART DTS patch or the AMD CPER sample). Anything I must avoid?
