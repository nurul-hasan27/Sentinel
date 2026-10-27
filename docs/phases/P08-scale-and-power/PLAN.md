# P08 · Scale and power (A1, A2, F5, F6, F7, S8 + carried items) — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-27   ·   Builds on: P07a (closed 2026-10-27, tag phase-07a-done), P05 (cooling unit), P03 (Coordinator and ledger), P07a witness and blind-window work
Scout report: read-only, 2026-10-27, summarised in section 3; every statement there carries its label ([fact] with a link or path, [reading], [assumption], [unknown]). Nothing is posted or filed anywhere. Public sources only; nothing about any employer's internal systems.

## 1. In plain words
Until now one emulated BMC watched one rack. P08 asks what happens with several: can one BMC show the others in one view (aggregation), can a second BMC take over when the first one dies without losing a safety hold (failover), can the rack's power be watched and capped when it surges, can its energy be exported in the format monitoring tools read, and what is the carbon estimate for the energy used. You will see: a rack view with three BMCs, a killed BMC replaced by its partner with the leak hold still on, a power surge capped back under budget with every step in the ledger, a metrics page a monitoring tool accepts, and a carbon line that says exactly what it estimates. Everything is emulated; every number says so.

## 2. Scope
In scope (inventory IDs):
- **A1** rack aggregation: one aggregator BMC and satellite BMCs (target 2 satellites), using bmcweb's Redfish aggregation.
- **A2** backup-BMC failover prototype: an active and a passive BMC, a heartbeat, a takeover that keeps open holds and the ledger story intact, split-brain handling. Labelled "prototype, not IBM RBMC".
- **F5** energy telemetry export in OpenMetrics text format, validated by a standard parser.
- **F6** adaptive surge capping: a power-surge stimulus, a graded Coordinator response that sets a power cap with read-back.
- **F7** carbon accounting: energy times a static, attributed grid-intensity table; an estimate with an honest label.
- **S8** predictive drain advisor: research only, **stretch** (see section 10); method and replay on public data only if you allow the download.
- Carried items: hot-plug re-discovery of I²C/USB lanes after a cable cut; an explicit "state manager ready" wait in stories; moving the P07a bench workaround for the I²C stall to mctpd's own recovery if our pin allows; the bench becomes multi-instance.
Out of scope (and why):
- Real hardware, real power meters, real grid data feeds: emulator only (criterion 6 of P07 stays open).
- Writing a competing implementation of IBM's redundant-BMC application (Gerrit 71535 and others, open): we only borrow its published design and merged interfaces for a labelled prototype.
- A data-sync service for the failover (IBM's rsync-based design 71039 is unmerged): ours is the ledger copy the witness code already makes.
- Posting, commenting or filing anything upstream (D-014 gate unchanged).
- Our own fix for the bmcweb prefix bug (open change 92257): we use the REST registration route, which does not hit it.

## 3. What already exists (scout 2026-10-27, read-only)
| Need | Found | Decision | Reason |
|---|---|---|---|
| A1 aggregation | bmcweb `redfish-aggregation` meson option (default off, meson.options:493) and docs/AGGREGATION.md [fact, bmcweb 63a18f4, 2026-10-24]. Two ways to add a satellite: entity-manager `SatelliteController` (HTTP, no authentication, only one satellite allowed) or `POST /redfish/v1/AggregationService/AggregationSources` (https URL, user, password; prefix is a random id). Resources become `/redfish/v1/<Collection>/<prefix>_<id>`. Single prefixed resources are forwarded with any method; top-level collections are merged on GET; JsonSchemas, $metadata and collection-only links are not. Bug at HEAD: single-resource forwarding only recognises REST-added sources plus a hard-coded prefix; fix 92257 open. Mixing both ways empties the list [reading]. REST-added sources are kept in memory only [reading], so they must be re-registered after a bmcweb restart. IBM enabled it in meta-ibm (83567, merged 2025-09-24) | **integrate** | rebuild bmcweb with the option; register satellites over REST with a block; our image has no entity-manager, so no mixing. [unknown] works on our pin: task 0 checks |
| A2 interfaces | merged: `State/BMC/Redundancy` (Role Active/Passive/Unknown, RedundancyEnabled, FailoverImminent, FailoverInProgress, DisabledRedundancyReasons), `Control/Failover` (StartFailover); phosphor-logging `redundant-bmc` option; meta-phosphor `redundant-bmc` feature [fact, changes 80750, 82465, 86960, 78371, 83357, 88779, 82874] | **reuse** the interfaces and names | our prototype speaks the same D-Bus vocabulary |
| A2 design | RBMC design 70233 [fact, Gerrit, updated 2025-11-11]: heartbeat about once per second, 5 s missed means a problem, wait up to 5 minutes for the sibling at start-up, FailoverImminent for 10 s then reset the old active; code versions must match. The RBMC application (71535 and related, Matt Spinler) is still open since 2024; IBM's link is FSI, a network daemon "could" be written | **reuse the design as the specification**, build a network heartbeat prototype | their app is unmerged and FSI-specific; we do not copy it |
| A2 state | no public data-sync repository found [unknown] (design 71039: rsync plus inotify) | **reuse our own** ledger replication (P07a witness client) | holds are derived from the ledger, so a replicated ledger is enough for a prototype |
| F5 exporter | no OpenMetrics or Prometheus endpoint in any OpenBMC project [fact, Gerrit search 2026-10-27]; telemetry service and MetricReports exist behind bmcweb; sensors have an energy namespace (Joules). Off-box bridges exist (stackhpc/redfish_exporter, sapcc/redfish-exporter, Comcast/fishymetrics, ipmi_exporter; all Apache-2.0 or MIT) | **new** small exporter on the BMC; **integrate** prometheus/client_python's OpenMetrics parser (Apache-2.0, pure Python) as the test oracle | needs your OK to `pip install prometheus-client`; promtool is a 100 MB download and does not check OpenMetrics strictly [reading], so not used |
| F6 capping | `Control.Power.Cap` (PowerCap, PowerCapEnable, limits, ExceptionAction, CorrectionTime) in phosphor-dbus-interfaces; bmcweb serves Power/PowerLimit/LimitInWatts and EnvironmentMetrics PowerLimitWatts mapped to Cap; phosphor-power does **not** implement capping [fact]. Open: pldm 85852 (Cap via PLDM numeric effecters), bmcweb 86196 (Controls schema), 95775, 90569. DMTF Control v1.4.5 (ControlMode, SetPoint, DeadBand, ControlDelaySeconds). Public prior art: Dynamo (Facebook, ISCA 2016), Thunderbolt (Google, OSDI 2020), "Power Stabilization for AI Training Datacenters" arXiv 2508.14318 (ramp-rate limits and a power floor; one figure from a secondary summary, weak) | **integrate** the Cap interface (our emulated host publishes it); **new** surge policy in the Coordinator | no merged implementation to reuse; we do not carry 85852 |
| F7 carbon | UK Carbon Intensity API (CC BY 4.0), Ember yearly data (CC BY 4.0), EPA eGRID2023 (US government work, public domain [reading]); Green Software Foundation SCI = ISO/IEC 21031:2024: SCI = (O + M) per R, O = E x I, E in kWh, I location-based gCO2e/kWh [fact] | **new** calculator with a small static, attributed table (UK and eGRID subregion), SCI operational part only | no grid feed (offline, reproducible); embodied M excluded and said so |
| S8 drain advisor | public work: Delta GPU resilience study (arXiv 2503.11901), ByteDance (SYSTOR 2023, precision 46.3 to 85.4 %), Titan GPU data (SC20, public data, repo without licence file), Meta RSC (arXiv 2410.21680, secondary figure weak); AcmeTrace (CC BY 4.0) has failure times and DCGM logs [fact] | **new**, research only | no claim of accuracy beyond what the papers report |
| I²C robustness | mctpd 2.7 (2026-09-18) adds CAP_NET_RAW (our bench drop-in is no longer needed there); `Endpoint1.Recover` and `Connectivity` exist since 2.6 [fact]; OpenBMC master still pins mctp 2.6 [fact]; periodic discovery open (mctpd #177, #174, #165). Kernel mctp-i2c fixes landed in 6.18-dev (duplicate data, skb leak, flow length); [unknown] whether our kernel pin has them | **reuse** `Recover`; **bump** mctp to 2.7 only if the layer allows (task 0) | the P07a bench workaround (Remove then SetupEndpoint) stays until then |
| Several emulated BMCs on the Mac | QEMU 11.x has `socket`, `stream`, `dgram` netdev backends (no root); `vmnet-*` needs sudo or an Apple entitlement (QEMU issue 1364). This Mac has 8 GB RAM, 8 cores, 14 GB free disk [fact, measured today]; one BMC is `-m 1024` and uses about 100 % of one core under TCG | **integrate**: user networking with host-forwarded ports (as the witness and cooling unit already use); no vmnet | three BMCs may swap on 8 GB: task 0 measures; the three-BMC run may need the cloud host |
Open upstream work to coordinate with (nothing is contacted): Matt Spinler (IBM: 70233, 71535, 90113, 90114, 93903), Ramesh Iyyar (71039, 76289), Janet Adkins (bmcweb 82790), Abhilash Raju (bmcweb 71685, 92257), priyair (87711), Aditya Kurdunkar (85852, 86196), Abhist Chauhan (95775), CodeConstruct/Jeremy Kerr (mctpd #174, #177, #165).

## 4. Design
Components and where they live
- **Bench:** `LocalBench` becomes instance-aware (instance number gives its own ports, run directory and QMP/serial sockets; `bench/qemu-local.sh` takes an instance). The first BMC keeps today's ports (2222/2443) so every older story and every older bundle stays valid.
- **Aggregator (BMC 1)**: image with bmcweb built with `redfish-aggregation=enabled`; satellites registered over REST by the block `scale/satellite`; the satellite's https port is reached through the bench host (10.0.2.2:<forwarded port>), as the cooling unit already is.
- **Satellite BMCs (BMC 2, 3)**: the same image; independent Coordinators, ledgers and keys.
- **Peer failover (BMC 1 active, BMC 2 passive):** new `sentinel-peer` service (C++, small) implementing role, heartbeat (1 s, 5 s missed), FailoverImminent (10 s), takeover; it speaks the merged `State/BMC/Redundancy` and `Control/Failover` interfaces. Heartbeat travels over HTTP through the bench host (labelled "bench network, not a dedicated link"). The passive BMC receives the active's ledger lines and signed checkpoints with the existing witness client; on takeover it writes `peer_takeover` and re-opens every hold that was open in the copy (`hold_inherited`, naming the peer ledger index); a resumed old active that finds an active sibling demotes itself (split-brain rule: the BMC that took over wins).
- **Power model and emulated host power:** `emulators/power` (model like the thermal plant: fixed numbers, labelled) publishes D-Bus sensors (power, energy) and a `Control.Power.Cap` object on the BMC through a small service `sentinel-power-sim`; the bench sets the modelled workload. A model of ours: not real hardware.
- **Surge capping (F6):** a facility report of kind `power` goes through `onFacility` like leak and pump reports; a new rule kind sets the cap through an actuator step `set_power_cap` that reads the cap back; the budget and ramp-rate limit come from `rules.json`. Holds and approvals work as before.
- **Exporter (F5):** `sentinel-exporter` (C++, new): `/metrics` in OpenMetrics text with `# EOF`; families for Coordinator decisions by verdict, open holds, ledger size and witness state, facility readings (pumps, valve, leaks), power and energy. Binds to loopback by default; a LAN bind is a config option and, if enabled, goes on the documented-door list of the exposure check (H4).
- **Carbon (F7):** `orchestrator/sentinel/carbon.py` plus the block `observe/carbon-report`: SCI operational part `E x I`, table in `docs/data/grid-intensity.json` with source, year, region and licence.
- **Drain advisor (S8, stretch):** research notes and an offline replay tool; not a BMC component.
- **Console:** a Rack view (satellites, roles, holds, last heartbeat, failover timeline) and a power chart reusing the thermal chart component.
Data flow
```mermaid
flowchart LR
  subgraph Mac
    B[bench + stories] --> A[BMC 1 aggregator / active]
    B --> S2[BMC 2 satellite / passive]
    B --> S3[BMC 3 satellite]
    B --> P[power model + CDU simulator]
  end
  A -- Redfish aggregation via host port --> S2
  A -- Redfish aggregation via host port --> S3
  A -- heartbeat + ledger copy via host --> S2
  P -- sensors, cap --> A
  A -- /metrics --> M[OpenMetrics parser test]
```
New or changed interfaces
- Redfish: `AggregationService/AggregationSources` (used, not changed); metrics text endpoint (new); `Control.Power.Cap` D-Bus (used).
- D-Bus: peer service uses `xyz.openbmc_project.State.BMC.Redundancy` and `Control.Failover`; Coordinator gains methods `PeerRole`, `ImportPeerLedger` (read-side) and a facility kind `power`.
- Block manifests: section 5.
New trace nodes (to add to docs/nodes.yaml): `satellite-bmc`, `peer-bmc`, `peer-service`, `power-model`, `exporter`, `metrics-parser`, `carbon-table`.

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| scale/satellite | system | n (instance), role (satellite or peer), register (true/false), image | bmc.running → satellite.up, aggregation.registered | prototype |
| scale/rack-view | observe | expect (members), compare_direct (bool) | satellite.up → rack.viewed | prototype |
| fault/kill-bmc | fault | instance, mode (stop, kill, pause), resume_after_s | satellite.up → bmc.killed | prototype |
| scale/failover-check | check | heartbeat_s, max_takeover_s, expect_holds, split_brain (bool) | peer.pair → failover.checked | prototype |
| facility/power-model | stimulus | action (start, set-load, read), budget_w, load_w | bmc.running → power.model | prototype |
| facility/power-surge | stimulus | from_pct, to_pct, ramp_s, cap_fail (bool) | power.model → surge.injected | prototype |
| observe/metrics-check | check | url, expect_families, tolerance | bmc.running → metrics.checked | prototype |
| observe/carbon-report | observe | region, table, energy_kwh or from_metrics | metrics.checked → carbon.reported | prototype |
| observe/drain-advice (stretch) | observe | trace, rule | – → drain.advised | planned |
| fault/restore-lane (changed) | fault | recovery (bench or mctpd) | lane.cut → lane.restored | built |
Every block gets README, manifest and a `tests/` folder (contract test); every result says "emulated, not real hardware" and what it does not prove.

## 6. Tasks in order (one commit each, each with its own check)
0. **Pin check, housekeeping and memory spike** (about 0.3 VM hours): on the cloud host read our bmcweb pin (does `redfish-aggregation` exist), the mctp version, the kernel pin (are the mctp-i2c fixes in), and whether mctp 2.7 can be bumped by a bbappend; on the Mac delete scratch images (`x-*`, `s2` to `s9`) and measure resident memory of 1, 2 and 3 BMCs at `-m 1024` and `-m 768`. Check: a table of the answers in LOG.md; decision recorded: Mac runs 2 BMCs, 3 BMCs run on the Mac only if the measure says so, else on the cloud host.
1. **Multi-instance bench:** `LocalBench(instance=n)`, per-instance ports and sockets, `qemu-local.sh up <n>`, teardown of all instances, unit tests; instance 0 identical to today. Check: all existing stories still pass on instance 0 (a sample of ten) and a new test starts two BMCs side by side; `make test` green.
2. **Image s11:** bmcweb aggregation on, mctp bump if allowed, `sentinel-peer`, `sentinel-power-sim`, `sentinel-exporter` recipes (skeletons that start and register on D-Bus). Check: image boots; units active; `make smoke`.
3. **A1 aggregation:** block `scale/satellite`, `scale/rack-view`, story **E24**. Check: aggregator lists the satellites with prefixes within 60 s of registration; a satellite resource through the aggregator equals the direct GET apart from the prefix; with a satellite killed the aggregator answers the documented failure within 10 s and the rack view marks it unreachable; after restart and re-registration it is back within 120 s; 3 of 3 runs.
4. **Hot-plug re-discovery and I²C recovery (carried):** use mctpd `Recover` and `Connectivity` (and 2.7 if bumped); change `fault/restore-lane`; story **E41**. Check: after a cable cut and restore the lane carries traffic again within 60 s with no Remove or SetupEndpoint from the bench, 6 of 6 runs; if the pin cannot do it, the P07a bench workaround stays and this is reported as not met.
5. **A2 failover:** `sentinel-peer` (roles, heartbeat, imminent, takeover, demote), ledger copy and `hold_inherited`, `fault/kill-bmc`, `scale/failover-check`, stories **E25** and **E25b** (split brain). Check: kill the active; the passive is Active within 20 s (5 s missed plus 10 s imminent plus margin) in 3 of 3 runs; the open leak hold is open on the new active (100 %); a leak injected after the takeover is answered within 10 s of the new active's start; the paused old active, resumed, demotes within 10 s in 3 of 3 runs; no run shows two Active BMCs for more than 10 s.
6. **Power model and surge capping (F6):** `emulators/power`, `sentinel-power-sim`, facility kind `power`, actuator `set_power_cap` with read-back, story **E26**. Check: a surge from 60 % to 130 % of budget in 2 s; the cap is set and read back; modelled power is under budget within 10 s and stays under for 60 s; the cap is removed after load returns to normal; with `cap_fail` the failure is recorded and the response escalates one grade; the ledger shows the decision chain; 3 of 3 runs.
7. **Exporter (F5):** `sentinel-exporter`, block `observe/metrics-check`, story **E40** (first half). Check: the OpenMetrics parser (prometheus-client, after your OK) accepts the page including `# EOF`; the listed families exist; values agree with the Redfish reading and the ledger within tolerance; the exporter is not reachable from outside unless configured; H4 exposure check updated and passing.
8. **Carbon report (F7):** `carbon.py`, table with attribution, block `observe/carbon-report`, story **E40** (second half). Check: for a known energy and factor the result equals the hand calculation to three decimals; the label text is present in the output and the trace; the table lists source, year, region and licence for every row.
9. **S8 drain advisor (stretch):** reading notes and an offline replay tool; run on public data only if you allow the download; otherwise method only. Check: `docs/research/drain-advisor.md` with sources and the accuracy numbers the sources themselves report, and "not run" where we did not run it.
10. **Console:** Rack view and power chart; Playwright tests on recorded runs; browser check by screenshot. Check: tests pass; the screens carry the emulated banner and model labels.
11. **Regression and final images:** build the final images (default and hardened), run the whole P07a evidence set again plus E24 to E26, E40, E41, `make test`, the C++ tests under the sanitizers, the wire cross-check; every bundle's `env.json` names the final image; independent verifier review; fix what it finds.
12. **Docs and close:** READMEs, ADRs 0040 to 0044 (aggregation route, peer failover prototype, exporter, surge policy, carbon estimate), glossary, nodes, reuse and upstream registers, clean-room file, VERIFY, REPORT (plain English first), STATUS, devlog. STOP for your acceptance.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence location |
|---|---|---|---|
| Aggregation | E24 (3 runs) | members listed within 60 s; resource equals direct GET apart from prefix; killed satellite reported within 10 s; recovery within 120 s | evidence/P08/ |
| Failover | E25, E25b (3 runs each) | takeover at most 20 s; hold preserved 100 %; leak after takeover answered within 10 s; old active demotes within 10 s; never two Active for more than 10 s | evidence/P08/ |
| Surge capping | E26 (3 runs) | under budget within 10 s and for 60 s; cap read back; failure variant escalates; ledger chain complete | evidence/P08/ |
| Metrics | E40 | OpenMetrics parser accepts; families present; values agree within tolerance; not reachable from outside by default | evidence/P08/ |
| Carbon | E40 | equals hand calculation to three decimals; label and attribution present | evidence/P08/ |
| Lane recovery | E41 (6 runs) | traffic back within 60 s with no bench help, or reported as not met | evidence/P08/ |
| Drain advisor (stretch) | notes | sources and their own reported accuracy; "not run" where not run | docs/research/ |
| Tests | `make test`, `make cpp-sanitize`, `make shield`, console tests | all pass | VERIFY.md |
| Regression | P07a evidence set on the final images | every story passes, failures listed with causes | evidence/P08-regression/ |
| Wire | `bench/crosscheck-pcaps.py` | tshark and our decoder agree, no empty capture | VERIFY.md |
| Honesty | labels | every block and result says emulated; metrics, carbon and surge say model or estimate; no claim beyond the data | review |
| Docs and cost | list in section 9; COST-LEDGER | present; within section 11 | ledger |

## 8. Demo story for this phase
`stories/e24-rack-aggregation.yaml`, `e25-bmc-failover.yaml`, `e26-surge-capping.yaml`, `e40-metrics-and-carbon.yaml`, `e41-lane-recovery.yaml`; all run with `--step`. The audience sees: a rack view with three BMCs; the active BMC killed while a leak hold is on, the partner taking over with the hold still on and answering a new leak; a power surge capped back under budget with the ledger chain beside it; a monitoring-format page validated by a parser and a carbon line that states what it is. Banner on every screen: "emulated, not real hardware; model power and estimated carbon".

## 9. Documentation outputs
Block READMEs (8), ADRs 0040 to 0044, glossary (aggregator, satellite, active/passive, split brain, surge cap, OpenMetrics, SCI), nodes.yaml, reuse register (rows below), upstream-status (items to watch: 92257, 71535, 85852), clean-room file (each new source above), LOG, VERIFY, REPORT, devlog, `docs/research/drain-advisor.md`, updated `docs/DEMO-P08.md` runbook and a manager one-pager.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Three BMCs do not fit in 8 GB on the Mac | high | run two BMCs on the Mac (aggregator plus one satellite, which is also the failover pair) and the three-BMC run on the cloud host (about 1 VM hour); say so in the report | decided in task 0 |
| bmcweb aggregation behaves differently on our pin (the prefix bug, in-memory sources) | medium | REST registration route only; re-register after restart in the block; report any limit | 1 day |
| Our own peer prototype is mistaken for IBM's RBMC | medium | the label "prototype, not RBMC" in code, block, story and report; we reuse names and the published design only | – |
| The I²C stall comes back with several BMCs or the pin cannot do `Recover` | medium | keep the P07a bench check; report E41 as not met rather than hiding it | 1 day |
| Timing flakiness from three emulated BMCs loading one Mac | high | stories run sequentially, settle waits, 3-of-3 criteria evaluated on idle machine; failures reported with causes | – |
| Power, carbon and prediction claims drift beyond the data | medium | labels ("model", "estimate"); S8 repeats only what the papers report; verifier review | – |
| Scope: five features plus carried items | high | S8 and F7 are the first to cut (S8 is stretch); the plan lists them so the cut is a decision, not a surprise | review at task 6 |
| Disk: 14 GB free on the Mac | medium | task 0 deletes scratch images (about 1.2 GB) and old run directories; new images are 64 MB each | task 0 |

## 11. Effort and cloud cost estimate
Effort: 12 to 16 working days (tasks 0 to 2: 2 days; A1: 2; carried lane work: 1 to 2; A2: 3; F6: 2; F5 and F7: 2; console and regression: 2; stretch S8: 1 to 2 if kept). Cloud: 3 image builds (default and hardened final, plus 1 or 2 test builds) and the three-BMC run: **4 to 5 VM hours, about $0.8 to 1.0; cap 6 h / $1.2** (the same per-phase cap as before; P07a used 4.8 h). The VM is announced and deallocated every session. Disk: images 64 MB each, bundles small; Mac free space 14 GB.

## 12. Questions for Nurul
Proposed answers in bold.
1. **Target: aggregator plus 2 satellites (3 BMCs); run on the Mac if task 0 shows it fits, else the three-BMC run on the cloud host; the failover pair is BMC 1 and 2.** Accept?
2. **Rack-level safety across BMCs: include the minimal version (an open critical-leak hold on one BMC shows in the rack view and is read by the aggregator's Coordinator, but does not itself hold the others), no cross-BMC enforcement in this phase.** Accept?
3. **Failover design: our network-heartbeat prototype with ledger copy and inherited holds, labelled "prototype, not IBM RBMC"; no copy of unmerged IBM code.** Accept?
4. **Exporter binds to loopback by default; a LAN bind is a config option and would be added to the documented doors.** Accept?
5. **Downloads: `pip install prometheus-client` (pure Python, Apache-2.0) as the OpenMetrics test oracle. Not downloading promtool. A public dataset for S8 (AcmeTrace, CC BY 4.0, size to be checked) only with your separate OK.** Accept?
6. **S8 is a stretch item: reading plus method first; it is the first thing cut if time runs short.** Accept?
7. **Carbon table: UK Carbon Intensity (CC BY 4.0) and EPA eGRID subregions, static values with attribution, SCI operational part only, embodied part excluded and said so.** Accept?
8. **mctp: reuse `Recover` and bump to 2.7 if the layer allows it; otherwise keep the P07a bench workaround and report E41 as not met.** Accept?
9. **Story numbers: E24 to E26 as in PHASES.md, plus E25b, E40 and E41 (E27 and E30 to E39 are taken).** Accept?
10. **Sequencing with P07h: you approve P07h R2 yourself; P07h R3 (including A6, a peer BMC covering the blind window) starts after P08's failover exists so it can reuse it.** Accept?
11. **Cost cap 6 h / $1.2; I announce each VM session and deallocate it.** Accept?
12. **Wording rule as in P07a: "demonstrated in the emulator", never "closed" or "met" until you accept; limits listed in every report.** Accept?
