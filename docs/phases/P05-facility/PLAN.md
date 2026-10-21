# P05 · Facility (F1–F4) + three items carried out of P04 — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-21   ·   Milestone: **M2 "pitch cut"** (interim report + first recorded demo)

## 1. In plain words
Liquid-cooled racks add a new way for a server to hurt itself: a leak. In P05 the BMC learns to notice a leak (a sensor line goes active), to tell *how bad* it is (a drip in the pan is a warning, water in the tray or manifold is critical), and to answer in grades through the Safety Coordinator: record and watch, close the cooling valve, block risky actions (like a firmware update), and request a power-off. A pretend cooling unit (CDU) with pumps and valves shows the other side: a pump can fail, a valve can be told to close. Everything is visible live, with the real events. The phase ends with the first "pitch" story, **"a bad night in the rack"**: an error report, a cut cable, a forged part and a leak during an update, all in one run. Three loose ends from P04 are closed here too: push events (SSE) in Redfish, the acknowledgement-latency spikes that make failover stories flaky, and `tests/` folders for the older blocks. All emulated, labelled so.

## 2. Scope
In scope (inventory IDs): **F1** leak detection daemon · **F2** Redfish LeakDetection routes · **F3** cooling unit (CDU) model · **F4** graded leak response through the Coordinator.
Carried from P04 (mandatory, named by Nurul 2026-10-21 and in docs/BACKLOG.md):
1. **Redfish push events (SSE)** for new events: rsyslog rule feeding `/var/log/redfish`, journal messages with `REDFISH_MESSAGE_ID`, registered message ids; S7 completed (LogEntry in P03, Event here).
2. **Acknowledgement-latency spikes** that make lane-failover stories flaky (2 % of reports over 1 s on the P04 image): measure where they come from, fix what is ours, and make the stories deterministic.
3. **`tests/` folders for the 16 older blocks** (list in §6 task 3) and a contract test that makes `tests/` mandatory for every block.
Also here (small, from the backlog): show the BMC's own timestamps in the evidence view; entity-manager inventory so Redfish `Chassis` is not empty (check, not a gate).
Out of scope (and why):
- Writing our own LeakDetection/CoolingUnit Redfish routes: an open NVIDIA change exists (94207/94266); duplicating it would waste effort. We carry it as a patch.
- NVIDIA SMA GPU leak sensors (need an MCTP GPU), ADC leak sensors (QEMU's ADC has no settable value), real pumps/valves hardware.
- `lifecycle/stage-update` (P07): the update step of the pitch story is a **real Coordinator decision** for `firmware.activate` (`Decide`), not a real firmware update; the story says so.
- Hot-plug re-discovery for I²C/USB lanes: moved to P08 (scale).
- Posting anything to Gerrit or the list. Same rule as before: nothing without Nurul's go.

## 3. What already exists (scout 2026-10-21, read-only; UNVERIFIED items are checked in the named task)
| Need | Found | Decision | Reason |
|---|---|---|---|
| F1 leak daemon | dbus-sensors `src/leakdetector/` (Jagpal Singh Gill, first commit 15dde86 2024-10-16, latest 5f23c03 2026-09-23, Apache-2.0): GPIO-based, libgpiod v1 `find_line(PinName)`, both edges; opens phosphor-logging entries (`lg2::commit`/`resolve`) and starts `xyz.openbmc_project.leakdetector.{warning,critical}.{assert,deassert}@<Name>.service` (units are supplied by the platform) | **reuse** | Merged; nothing to write |
| F1 design/API | `docs/designs/liquid-leak-detection.md` (merged 2025-08-22, CC-BY-4.0); PDI `State/Leak/Detector`, `DetectorGroup`, `Configuration/GPIOLeakDetector`, event YAMLs `LeakDetectedCritical/Warning/Normal` mapped to the DMTF `Environmental` registry | **reuse** | |
| F1 configuration | entity-manager schema `leak_detector.json`: Name, Type `GPIOLeakDetector`, SubType `LeakSensingCable`, **PinName** (a *named* kernel GPIO line), Polarity, Level (Critical/Warning); a real example in `configurations/meta/catalina/…` | **new**: our evb JSON only | Our evb DTS has **no `gpio-line-names`** → one kernel/DTS patch |
| Not in our image | `dbus-sensors` and `entity-manager` are not installed on `obmc-phosphor-image` evb (default runtime providers are phosphor-hwmon / inventory-manager); `PACKAGECONFIG[leakdetector]` is off by default | **modify** in meta-sentinel | size on the 64 MiB flash UNVERIFIED → measured in task 8 |
| F2 Redfish routes | **Nothing merged.** Open: Gerrit **94207** "LeakDetection and detectors" (Eric Liu, NVIDIA, ps8, CR+1 ×2, Verified+1) and test change 94266; schemas are in bmcweb (LeakDetection 1.2, LeakDetector 1.6, CoolingUnit 1.5, CoolantConnector 1.4, Pump 1.2, ThermalEquipment 1.2). No open change for CoolingUnit/Pump/Valve routes | **integrate** 94207+94266 as patches (fit checked in task 2) | in review; may change |
| F3 valve/pump | Merged PDI: `Control/Valve`, `Inventory/Item/Valve`, `Configuration/GPIOValve|AnalogValve`, `State/Valve.events.yaml`, `State/Pump.events.yaml` (PumpFailed/Restored → Environmental). Open: dbus-sensors **82574** valve monitor (Gill, ps16, CR+1) and follow-ups. No pump daemon, no CoolingUnit route | **watch** 82574; **new**: a small CDU *simulator* that speaks the Redfish liquid-cooling model, reusing the PDI event names | duplication risk with 82574 → ours stays a simulator |
| F3 CDU mockup | DMTF Redfish-Publications `mockups/public-cooling-unit/` (CDU, LeakDetectors, 18 sensors, pump controls, ThermalEquipment, EventService; last commit 2026-09-16, BSD-3), DSP2064 1.1.0 "Redfish for Liquid Cooling Equipment" | **reuse** as the shape of our simulator's answers | static mockup → we add state and behaviour |
| F4 graded response | In the leakdetector: Level → systemd template units per detector; reference pattern in `meta-facebook` (`mf-fb-liquid-cooled`: handler scripts, valve close, Redfish rack force-off) | **integrate the pattern**, code written fresh | licence of the scripts UNVERIFIED → we copy no code |
| Carried 1: SSE | bmcweb's default path tails `/var/log/redfish` via inotify, only once an event subscriber exists; line format `<RFC3339> <RegistryId.Major.Minor.Key>,<args>`; the D-Bus path (`redfish-dbus-log`) is "non-functional, to be removed Q2-2026". The rsyslog rule exists only in vendor layers (e.g. meta-intel-openbmc `RedfishTemplate`). MessageIds must be compiled-in registry entries (Base, OpenBMC, **Environmental 1.1.0** which has LeakDetectedCritical/Warning/Normal, PumpFailed…) | **modify config** (rsyslog + imjournal + rule) and have the Coordinator log with `REDFISH_MESSAGE_ID` | `lg2::commit` entries do **not** reach SSE → we bridge from the Coordinator |
| GPIO injection | QEMU `hw/gpio/aspeed_gpio.c` exposes a bool QOM property per pin; qtest uses `qom-set gpioV4 true` on `/machine/soc/gpio`; kernel config has no `GPIO_SIM`/`GPIO_MOCKUP`; QEMU ADC has no settable value | **integrate**: QMP `qom-set` + DTS `gpio-line-names` | QMP path on our patched fork UNVERIFIED → task 4 |
Open upstream work to coordinate with (public names only, nothing posted): Eric Liu (94207/94266), Jagpal Singh Gill (leakdetector, valve monitor), Ed Tanous / Gunnar Mills (bmcweb), MichaelKao-Quanta, Eldin Lee, Patrick Williams.

## 4. Design
- **BMC:** `entity-manager` + `dbus-sensors` (leakdetector only) from the image; one evb configuration JSON with three `GPIOLeakDetector`s (`drip_pan` Warning; `tray` and `manifold` Critical) on named GPIO lines (DTS patch). The leakdetector starts our handler units `…leakdetector.{warning,critical}.{assert,deassert}@<name>.service`; each handler calls the Coordinator.
- **Coordinator (extended):** new D-Bus method `ReportFacility(kind, name, level, state)` and rule kind `facility` (JSON, like attestation): *graded response*. Grades: **0 dry**; **1 warning** → log, recommendation `inspect`, notice event; **2 critical** → actions in order: close the CDU valve, set hold `leak-critical` (blocks `firmware.activate` and `host.power_cycle`; released only by a named person), request chassis power-off through the real state manager (we claim the *request*, not an effect on the evb host), notice event. Pump failure → hold `cooling-degraded`, recommendation `reduce-load`. Every step is a ledger entry; a step that fails (valve unreachable) is recorded as such and escalates.
- **CDU simulator (host side, Python):** serves a Redfish liquid-cooling tree shaped like the DMTF public-cooling-unit mockup (CDU, pumps, valves, leak detector, sensors) with state and behaviour (close valve, fail pump, leak flag). The BMC reaches it over QEMU user networking (10.0.2.2). The Coordinator's *actuator* drives the valve with a Redfish `PATCH`/action and reads state back. Labelled "simulator".
- **Leak injection:** the block `facility/leak` flips the GPIO line with QMP `qom-set` on the running QEMU (no SSH, no fake events: the BMC's own daemon sees the edge).
- **Redfish:** bmcweb patches 94207/94266 serve `/redfish/v1/Chassis/…/ThermalSubsystem/LeakDetection`; EventService SSE carries `Environmental.1.1.LeakDetectedCritical|Warning|Normal` and `PumpFailed`, plus Coordinator events (graded response taken, hold set) with registered ids.
- **Data flow:**
```mermaid
sequenceDiagram
  participant Q as QMP (host)
  participant L as leakdetector (BMC)
  participant H as handler unit
  participant C as Coordinator
  participant V as CDU simulator (host)
  participant R as Redfish / SSE
  Q->>L: GPIO edge (leak line)
  L->>R: phosphor-logging entry + LeakDetection state
  L->>H: leakdetector.critical.assert@tray
  H->>C: ReportFacility(leak, tray, critical, asserted)
  C->>V: close valve (Redfish)
  C->>C: hold leak-critical, request power-off
  C->>R: journal REDFISH_MESSAGE_ID → /var/log/redfish → SSE event
  C->>C: ledger entry for every step
```
- **Trace nodes** to add: `gpio-leak`, `leakdetector`, `leak-handler`, `cdu-sim`, `valve`, `pump`, `redfish-events`.
- **Carried 2 (latency):** attribution experiment first (see §6 task 5): the same 1,000-report run with probes on/off, with the Coordinator/spdmd/lane-unit stopped one by one, and a host-load control; fix what is ours; give lane stories an explicit ack-timeout parameter with a documented default.
- **Honesty labels:** F1 = *built* (reuse + config); F2 = *prototype* (unmerged patch); F3 = *simulator*; F4 = *built (decision engine) / enforced for valve (simulator) and for the host power-cycle gate; power-off effect on evb not claimed*.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| `facility/cdu` | device | profile (rack-cdu), valve state, pump count | bmc.running → cdu.attached | simulator |
| `facility/leak` | stimulus | location tray\|manifold\|drip_pan; action assert\|clear | bmc.running → leak.injected | built |
| `facility/pump-fail` | fault | pump id; mode fail\|restore | cdu.attached → pump.failed | simulator |
| `facility/leak-state` | check | expect grade, valve state, hold, redfish state | leak.injected → response.checked | built (Redfish part: prototype) |
| `observe/redfish-events` | observe | filter message id, wait_s | bmc.running → events.read | built |
Whether the graded-response check is its own block or part of `leak-state` is decided in task 9. Also finished: `tests/` for the 16 older blocks (carried 3).

## 6. Tasks in order (each: one commit and its own check; VM sessions marked **VM**)
Part A — Mac only, no VM:
1. Contract first: `test_block_contract` fails when a block has no `tests/`; story/trace schema additions (`source_time_us`, new nodes); BMC timestamps shown in the evidence view. Check: contract test red (16 blocks), then green with task 3.
2. Patch fit: fetch 94207/94266 against our bmcweb pin (rebase method of P04), leakdetector fixes 83809/92317, valve monitor 82574; record in `PATCH-FIT.md`. Check: table patch → applies → conflicts.
3. **Carried 3 — tests for the 16 older blocks**: `core/{coordinator-decision, enforcement-check, ledger-verify}`, `fault/{cut-lane, ledger-tamper, restart-coordinator, restore-lane}`, `observe/{redfish-get, redfish-test-event, sensor-read}`, `signal/{accelerator, cper-in-redfish, cper-replay, cper-stored}`, `system/{bmc-boot, bmc-reboot}` — fake-bench unit tests (parameters, assertions, event shapes), no live bench. Check: `make test` passes; contract test green.
4. QEMU GPIO spike (half a day, 3 attempts): `qom-set` on `/machine/soc/gpio` pins of our patched fork reaches a Linux gpiochip line (read with `gpiomon` on the BMC); pick the pins (avoid V0–V3). ADR 0019. Check: edge seen on the BMC from a host command.
5. **Carried 2 — latency attribution**: 1,000-report E01 runs under controlled conditions (probes on/off, services stopped one by one, host load control); report which factor owns the late acknowledgements. Check: table in `docs/phases/P05-facility/LATENCY.md` with the late-ack rate per condition; no fix before the data.
6. CDU simulator (`emulators/cdu/`): Redfish tree from the DMTF mockup shape, valve/pump/leak state machine, tests. Check: pytest; `curl` shows pump failure and valve closing change the tree.
7. Image recipes: entity-manager + dbus-sensors (leakdetector only) + evb config JSON; DTS patch `gpio-line-names`; handler units; rsyslog `imjournal` + `/var/log/redfish` rule; bmcweb 94207/94266; Coordinator facility rules, `ReportFacility`, actuator (valve over HTTP). `build-image.sh parse` first.
8. **VM session(s)** — kernel (DTS) + image build, copy to the Mac, deallocate; size measured. Check: image boots; `busctl` shows `xyz.openbmc_project.leakdetector`, State.Leak objects; `/var/log/redfish` is written; rootfs fits 64 MiB.
Part B — Mac with the new image:
9. Blocks, stories (E12–E14, flagship), console "grade" panel, block READMEs and `tests/`. Check: `sentinel validate`; Playwright on recorded fixtures.
10. **Carried 1 — SSE**: `observe/redfish-events` block, E04/E05 assert an event for the Coordinator's verdict; document why the CPER LogEntry itself is not an SSE event on this chain. Check: SSE client sees the event within 5 s of the verdict in the recorded run.
11. **Carried 2 — fix**: apply the fixes the data justifies; lane stories take an explicit ack-timeout; run each failover story 3× in a row. Check: all pass 3/3.
12. Live runs E12–E14 + flagship; fix glue bugs (≤4 VM rebuilds); evidence from a clean tree; P01–P04 regression on the new image; `make verify P=05`; verifier subagent; REPORT.md (**interim report for M2**) and the first recorded demo (terminal recording + console replay); STATUS.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence |
|---|---|---|---|
| F1 detector | E12 `stories/e12-leak-tray.yaml` | QMP edge on the tray line → within 5 s the BMC's own leakdetector creates a Critical leak entry (State.Leak.Detector, journal line "Critical leak detected"); on clear, a Normal event; every hop in the trace with its probe | evidence/P05/ |
| F4 graded response | E12 | in order, each a ledger entry: valve close requested **and confirmed by the simulator**, hold `leak-critical` set, chassis power-off requested; `firmware.activate` and `host.power_cycle` are `defer` while the hold is open and `allow` after a named person releases it | evidence/P05/ |
| Warning grade | E12b (drip pan) | warning only: recommendation `inspect`, valve stays open, no hold | evidence/P05/ |
| E13 pump failure | `e13-pump-fail.yaml` | CDU simulator pump fails → `PumpFailed` reaches the BMC as a Redfish event; Coordinator: hold `cooling-degraded` + recommendation `reduce-load`; restore clears it | evidence/P05/ |
| E14 leak during update | `e14-leak-during-update.yaml` | a firmware activation is requested (`Decide`), then a leak occurs: the answer is `defer`; after clear + release it is `allow`. Labelled: the update is a Coordinator decision, not a real flash | evidence/P05/ |
| Flagship | `stories/bad-night-in-the-rack.yaml` | runs end to end: CPER report → decoded; cable cut → failover; stolen certificate → refused; leak → graded response; activation → deferred; ledger verifies; "break it" edit caught at the exact entry. Runs with `--step`; recorded terminal + replay | evidence/P05/ |
| F2 Redfish | E12 | `GET …/LeakDetection` lists the detectors and the Critical state while asserted (prototype label); if the carried change does not build or work, the block says so and the failure is recorded, not hidden | evidence/P05/ |
| **Carried 1 SSE** | E12, E04 | an SSE client sees `Environmental.1.1.LeakDetectedCritical` within 5 s of the edge, and a Coordinator verdict event for the CPER story; the events carry the registered ids; `/var/log/redfish` shows the lines | evidence/P05/ |
| **Carried 2 latency** | E01 ×3, E02, E03, hbm-error-cable-cut, three-lane-failover, path-switch | cause table in LATENCY.md; late acknowledgements ≤ 0.5 % of 1,000 reports **or** the remaining cause is proven external with data; every lane-failover story passes **3 of 3 consecutive runs** | evidence/P05/ |
| **Carried 3 tests/** | `make test` | all 16 older blocks have `tests/` with ≥ 1 passing test each; contract test requires `tests/` for every block (fails on a new block without it) | pytest |
| Wire | `make verify P=05` | tshark and our decoders agree on all captures; no empty capture | evidence/P05/ |
| Regression | P01–P04 stories on the new image | all pass | evidence/P05-regression/ |
| Honesty | contract tests + UI | labels `built / prototype / simulator / planned`, "emulated", "power-off effect on evb not claimed" | tests |
| Image size | build log | rootfs fits 64 MiB; sizes of EM, leakdetector recorded | evidence/P05/ |
| Cost | COST-LEDGER | VM hours and $ within §11 | ledger |

## 8. Demo story for this phase
`stories/bad-night-in-the-rack.yaml` (`--step`): (1) an AMD memory error arrives and is decoded; (2) the cable is cut, the report takes the other lane; (3) a part with a stolen certificate is plugged in and refused; (4) a firmware activation is requested and allowed; (5) water appears in the tray: the leak detector fires, the valve closes, the hold is set, power-off is requested; (6) the same activation is requested again: deferred, with the reason in plain words; (7) the leak clears, a person releases the hold, the activation is allowed; (8) "break it": one ledger line is edited and the checker names it. Each step shows the real events and their probes; a "grade" panel shows the response level.

## 9. Documentation outputs
Block READMEs (5) with `tests/`; ADRs 0019 (GPIO injection), 0020 (graded response and actuator), 0021 (Redfish events path and registry choice), 0022 (CDU simulator scope); PATCH-FIT.md; LATENCY.md; glossary (leak detector, CDU, graded response, valve, pump, push event); reuse register and clean-room entries (DMTF mockup, DSP2064, design doc CC-BY-4.0); upstream-status rows (94207/94266 carried; nothing posted); manager log entry; LOG/VERIFY/REPORT (interim report for M2); first recorded demo.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| QMP `qom-set` GPIO does not reach the Linux line on our QEMU fork | medium | CONFIG_GPIO_SIM kernel fragment + configfs injection on the BMC (still the BMC's own daemon sees the edge) | 3 attempts |
| entity-manager + dbus-sensors too large for the 64 MiB flash | low–medium | build only the leakdetector + EM; drop other packages; ADR | after first build |
| bmcweb 94207/94266 do not build/work with our pin | medium | block labelled prototype; LeakDetection shown via D-Bus State.Leak only | 1 day |
| `/var/log/redfish` events do not reach SSE for registry reasons | medium | use only Environmental ids (already registered); else a local bmcweb registry patch | 1 day |
| Evb "power-off" has no visible effect (no host) | high | claim only the request and the state manager's acceptance; label it | – |
| Latency source is the host (Mac load/QEMU TCG), not ours | medium | proven with data; explicit ack-timeout parameter; stories assert per-run | measure first |
| Scope (facility + three carried items) too big | medium | order: tests/ (Mac), latency data, GPIO spike, then image; cut list agreed by name with Nurul at task 8 | review at task 8 |
| Kernel/DTS rebuild is slow | medium | one kernel build only; everything else in userspace recipes | – |

## 11. Effort and cloud cost estimate (announced before anything runs)
- Work: Part A ≈ 3–4 days (mostly Mac), Part B ≈ 3–4 days.
- VM: one longer first build (kernel + entity-manager + dbus-sensors + bmcweb patch, **≈1.5–2 h**), then 4–6 short rebuilds (3–5 min each). **Expected 3–5 VM hours ≈ $0.6–1.0; hard cap 8 h ≈ $1.6.**
- Mac disk: CDU simulator and fixtures are small; images +64 MiB each (two or three kept). No new installs expected.

## 12. Questions for Nurul
1. One phase with F1–F4 **and** the three carried items, in the order of §6 (Mac-only work first)? Any cut at task 8 is brought to you by name.
2. OK to carry the unmerged bmcweb LeakDetection change (94207 + test 94266) as patches, and watch (not carry) the valve monitor 82574? No posting upstream.
3. CDU = a **host-side simulator** shaped like the DMTF public cooling-unit mockup, driven by the Coordinator over HTTP (not a GPIO valve). OK?
4. **Power-off on the evb:** we record the request and the state manager's answer, and never claim a visible effect. OK?
5. One **kernel/DTS patch** (`gpio-line-names`) means one slow kernel build on the VM. OK, or prefer the GPIO_SIM fragment (also a kernel build)?
6. SSE: use the registered `Environmental` ids for leaks/pumps and a local bmcweb registry patch only if Coordinator events need their own ids (prototype). OK?
7. Latency acceptance: ≤ 0.5 % late acknowledgements or a proven external cause, and 3/3 consecutive passes for every failover story. OK?
8. Hot-plug re-discovery for I²C/USB moves to P08. OK?
9. VM cap $1.6 (8 h), expected $0.6–1.0. OK?
