# Phases

Each phase follows the gate in `CLAUDE.md`: plan → approval → build → verify → close.
A phase is done only when its stories pass, its blocks are documented, and REPORT.md
is accepted. Each phase's PLAN.md may refine this file; record such changes in
an ADR and update this file.

Every phase also delivers, without exception:
- its blocks visible in `sentinel blocks` and in the web console palette
- at least one story that a non-engineer can follow, runnable with `--step`
- run bundles for every acceptance check, curated into `evidence/PNN/`
- LOG.md (errors, decisions, dead ends), VERIFY.md (commands + real output),
  REPORT.md (plain-English summary first), updated reuse register and STATUS.md

---

## P00 · Bench and foundations
Goal: a reproducible cloud bench and a clean repository.
- Cloud host setup script (`bench/setup-host.sh`): packages, disk layout, sstate/downloads cache.
- Build OpenBMC `evb-ast2600` (`obmc-phosphor-image`); create `meta-sentinel` layer.
- Boot in QEMU `-M ast2600-evb`; SSH and Redfish reachable through port forwards.
- Repo skeleton (see layout below), Makefile, unit-test CI, docs skeleton.
- `docs/clean-room.md`, first `docs/reuse-register.md` entries.
- Quick wins: check Gerrit for CVE-2026-16141; if no fix, prepare one (H2).
  Generate the image SBOM and first CVE report (H7 baseline).
Verify: fresh host → `bench/setup-host.sh && make image && make bench-up && make smoke`
passes; ServiceRoot returns 200; image hash recorded in `env.json`.
Demo: none yet (terminal only).

## P01 · Demo spine (before any feature)
Goal: the block/story/trace machinery works end to end on the bare BMC.
- Trace schema v1 + validator; SDK; runner (validate, run, step mode, replay).
- Probes: journal, dbus, redfish-sse, qmp, ssh; normalizer and mappings.
- Run bundles; `sentinel` CLI; Textual terminal UI.
- Web console skeleton per the design canvas: scenario picker, journey player,
  evidence view, story composer (basic), live and replay over WebSocket.
- First blocks: `system/bmc-boot`, `system/bmc-reboot`, `observe/sensor-read`,
  `observe/redfish-get`.
Verify: story `hello-bmc` runs live and as replay; both render the same journey
(Playwright screenshots compared); 100% of live events carry a probe source; the
validator rejects a broken story with a clear message.
Demo: "Watch the BMC boot and answer its first Redfish request, step by step."

## P02 · Signal lanes (S1–S5) — the internship idea, rebuilt
> Must also pick up the owner-P02 items in docs/BACKLOG.md (first image rebuild with bmcweb SSE, meta-sentinel wiring, `wait_until`, web step gate).
- Host-side accelerator emulator: MCTP endpoint + PLDM terminus built on libpldm;
  CPER payloads from the libcper generator plus AMD-format samples from public docs.
- Lane A: MCTP over serial (QEMU UART ↔ host socket). Dependable baseline.
- Lane USB: investigate QEMU EHCI + usb-redir + a host USB gadget implementing
  DSP0283, with the kernel `mctp-usb` driver. Timebox; if blocked, document why
  and keep the lane as `prototype`.
- Lane I²C: QEMU has no MCTP-I²C endpoint upstream. Options to evaluate in the plan:
  a small QEMU I²C target device bridged to a socket, prior unmerged patches, or
  Renode. Pick one with an ADR.
- Lane manager (S5): detect a dead lane, switch, device-side retry. Zero lost reports.
- Blocks: `signal/accelerator`, `signal/cper-replay`, `fault/cut-lane`,
  `fault/restore-lane`, `signal/cper-stored`.
Verify: E01–E03 (1,000 records per lane stored; lane cut mid-stream loses none;
switch time measured). Our decoder output matches `tshark` on captured bytes.
Demo: an HBM error travels hop by hop; the cable is cut; the report takes the other lane.

## P03 · Error intelligence, Coordinator, Ledger (S6, S7, C2, C3)  → M1
- Coordinate with the CPER Event Logs design authors; implement or contribute the
  CPER Processor and an AMD vendor-GUID plugin.
- Redfish LogEntry/Event with decoded and raw CPER.
- Safety Coordinator v1 (rules file, holds, allow/defer/deny) and Evidence ledger v1.
- Blocks: `signal/cper-in-redfish`, `core/coordinator-decision`, `core/ledger-verify`,
  `fault/ledger-tamper`.
Verify: E04, E05, E27.
Demo: raw bytes → decoded AMD fields → plain verdict → Redfish event → ledger link.

## P04 · Trust (T1–T7)
- Reproduce the April 2026 findings on the open Gerrit chains (Renode if needed).
- Coordinate with chain owners; CHALLENGE, multi-endpoint, trust anchors, measurements.
- CoRIM store, appraiser, ComponentIntegrity, ML-DSA via libspdm 4.0 RC.
- Host-side responders: spdm-emu bridged onto an MCTP lane; identities genuine,
  stolen-cert, tampered-fw, unknown, pqc.
- Blocks: `trust/attach-device`, `trust/attestation-verdict`, `trust/quarantine-check`.
Verify: E06–E11. "Bug vs fix" view runs the same story against the unfixed and
fixed builds.
Demo: a forged part is refused at the exact step that used to be skipped.

## P05 · Facility (F1–F4)  → M2 "pitch cut"
- Leak detectors driven through QEMU (GPIO via QMP) or gpio-sim; entity-manager config.
- bmcweb LeakDetection routes (check Gerrit first); CDU simulator + daemon;
  CoolingUnit routes (prototype); graded responses through the coordinator.
- Blocks: `facility/leak`, `facility/cdu`, `facility/pump-fail`, `facility/leak-state`.
Verify: E12–E14. Flagship story "bad night in the rack" runs end to end.
Deliver: interim report + first recorded demo.

## P06 · Shield (H1–H7)
- Auth prober from bmcweb's route and privilege registry; secret scan rules;
  first-login password change; exposure check; IPMI off + posture score; fuzzing of
  the PLDM package parser and image verification; daily CVE watch as events.
- Blocks: `shield/probe-routes`, `shield/rakp-default-key`, `shield/posture`,
  `shield/bad-image`.
Also: automated CVE scan of the P00 SBOM (moved from P00, ADR 0002).
Verify: E15–E18; the CI gate fails on a deliberately broken route.

## P07 · Lifecycle (L1–L7)
- **P07 (done, prototype baseline for H2):** two-bank firmware device in the emulator;
  staged two-pass update; safety gate on Pre/PostUpdateTarget; health window and
  rollback; post-update attestation; BMC self-healing; dark-time baseline vs staged.
  Stories E20–E23c (E19 is the P06 CVE watch). Classified PROTOTYPE; production exit
  criteria in docs/phases/P07-lifecycle/EXIT-CRITERIA.md.

## P07a · Lifecycle closure and BMC self-update (H1 + H2 hardened)
- S: signed release list checked before the first byte (gate and update agent);
  reset-path audit and prevention design; authenticated, independently approved hold
  release; off-box ledger checkpoints and key stand-in; BMC firmware recovery
  procedure (emulator part, hardware remainder listed); lifecycle stories on the
  hardened image.
- H1: BMC image update with the blind window handled (safe fixed fan/pump state,
  host-side watchdog, resume and catch-up of missed events); peer-BMC cover (A2) as a
  simulated option. BMC image-upload tests stay blocked until D-014 is resolved.
- Blocks: `lifecycle/bmc-self-update`, plus changes to `lifecycle/stage-update`,
  `lifecycle/activate`, `fault/corrupt-image` and the new `observe/dark-time`.
Verify: stories numbered in the P07a plan (E24–E26 stay with P08).
Order: S first, then H1. P08 waits for P07a acceptance.

## P07h · Hitless research track (H3)
- Stages R0 frame, R1 read, R2 choose, R3 experiment, R4 conclude; each ends with a
  stop and a stage approval by Nurul (marker APPROVED-R1 and so on, see ADR 0033).
  R0–R2 may overlap P07a; R3 waits for the P07a-S review. Output docs/research/hitless/
  (00–09) and docs/devlog. Experiments are stories plus blocks (`lifecycle/handover`
  candidate, `observe/dark-time`), measured the same way for classic, staged and each
  candidate. Verdict scale: works in the emulator / works with conditions / partly /
  not feasible (with evidence) / needs real hardware.
Verify: the "dark time compare" story draws one timeline per approach from the real trace.

## P08 · Scale and power (A1, A2, F5–F7, S8)
- Aggregation across satellite BMCs (start with 2; more if the host allows);
  failover prototype; OpenMetrics exporter; surge capping; carbon report; drain
  advisor research with honest accuracy notes.
- Blocks: `scale/satellite`, `fault/kill-bmc`, `facility/power-surge`, `scale/failover-check`.
Verify: E24–E26.

## P09 · Stories, polish, report, video  → M3
- Composer polish, presenter mode, three flagship stories, full regression,
  24–72 h soak on the cloud host, footprint numbers, upstream status table,
  final report, demo recording script.
Verify: full regression green; every number in the report links to a bundle.

---

## Repository layout
```
CLAUDE.md
docs/        brief, demo system, phases, STATUS, adr/, devlog/, phases/, reports/,
             templates/, reuse-register, clean-room, upstream-status, glossary, nodes.yaml
bench/       cloud host setup, QEMU launch, image handling, port forwards
meta-sentinel/  Yocto layer: recipes, bbappends, kernel config fragments
upstream/    upstream clones for reading and building (gitignored, never edited)
patches/<repo>/  our changes to upstream, applied via meta-sentinel
daemons/     BMC-side C++ (meson, sdbusplus, GoogleTest): coordinator, ledger,
             lane-manager, appraiser, cdu, recovery, exporter, failover …
emulators/   host-side devices: accelerator, spdm bridge, cdu, satellites
orchestrator/  Python: sdk, runner, probes, normalizer, cli, tui, server, schemas
blocks/<plane>/<id>/   block.yaml, block.py, README.md, tests/
stories/     story YAML files, including E01–E27 and flagship stories
console/     web UI (Vite + React + TS)
tests/       cross-cutting tests
evidence/    curated run bundles (small) · runs/ (gitignored)
scripts/     approve.sh and helpers
```
