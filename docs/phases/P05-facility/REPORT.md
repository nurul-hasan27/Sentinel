# P05 · Facility (F1–F4) + three carried items — REPORT (interim report for milestone M2)

## For a manager (plain words)
A server rack cooled by liquid has a new way to fail: a leak. The emulated BMC now notices a leak by itself (a sensor line goes active, nothing is faked inside the BMC), tells how serious it is, and answers in steps through the Safety Coordinator: record and inspect for a small drip; for water in the tray, close the cooling valve (and confirm it really closed), put risky actions such as a firmware update on hold until a named person releases them, and ask for a power-off. A failing cooling pump gets a lighter answer (reduce load, hold updates until it is repaired). All of it is announced live by the BMC and written to the same tamper-evident ledger as everything else. The phase ends with the first pitch story, **"a bad night in the rack"**: an error report, a cut cable, a leak, a copied-certificate part and an update request in one run, then one line of the evidence is edited and the check names the exact entry. Everything is emulated: the cooling unit is a simulator, the power-off is a request (the evaluation board has no power-off unit), and the Redfish leak page is a prototype built on an unmerged upstream change.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| Leak detection daemon, its D-Bus objects and events | reused (merged upstream) + two small unmerged fixes carried (83809, 92317); configuration is ours | patches/dbus-sensors, meta-sentinel sentinel-facility |
| Redfish LeakDetection / LeakDetector routes | integrated: unmerged NVIDIA change (94207 + tests 94266) carried as patches; prototype | patches/bmcweb 0003/0004 |
| GPIO sensor lines | kernel DTS patch names three lines; host drives them with QMP `qom-set` (spike passed first try, ADR 0019) | patches/linux/0002, `facility/leak` |
| Graded response (grades, ordered steps, valve actuator with read-back, holds, escalation) | new, in the Coordinator (ADR 0020) | daemons/sentinel-coordinator |
| Cooling unit (CDU) simulator | new; Redfish tree shaped like the DMTF public-cooling-unit mockup (ADR 0022) | emulators/cdu |
| Push events (SSE) end to end | modified config + two one-hunk local bmcweb patches (0005 watcher, 0006 registry); Coordinator announces registered ids (ADR 0021) | meta-sentinel, patches/bmcweb |
| Blocks: facility/cdu, leak, pump-fail, leak-state, observe/redfish-events, fault/unplug-accelerator | new (cdu and pump-fail = simulator, leak-state Redfish part = prototype) | blocks/ |
| Stories: E12, E12b, E13, E14, bad-night-in-the-rack; E04/E05 extended | new | stories/ |
| Console: graded-response panel | new | console |
| Carried 1 SSE and carried 3 `tests/` for all 28 blocks: done. Carried 2 latency: measured and explained, explicit timeouts and a host-busy warning added; all five failover stories pass 3/3 (three-lane-failover needed a fix first, see Deviations) | LATENCY.md, tests |

## Evidence
VERIFY.md: 42 evidence runs from a clean tree, 41 pass; E12 leak → SSE event in 0.67 s; flagship passes end to end; 19 older stories pass on the new image; 240 Python tests, 55 C++ tests under ASan/UBSan, 15 Playwright tests. Files: evidence/P05, evidence/P05-failover, evidence/P05-regression, evidence/P05/latency.

## What it took
Reading the open-source pieces before trusting them paid off five times. (1) The plan assumed the standard event route would carry our events; bmcweb switches that route off when the log-entry feature (needed since P03) is on, and silently drops event ids it does not know; the leak daemon's own events carry no Redfish id here. Two one-line bmcweb patches and the Coordinator announcing the ids fixed it. (2) The first reaction to a leak took 14 s instead of 1 s because the emulated BMC is still starting services right after Redfish answers; the leak block now waits. (3) The power-off request reaches the state manager but the evaluation board has no power-off unit; the step is recorded honestly as "request delivered, nothing switched". (4) Late acknowledgements were not the BMC's services: stopping the Coordinator or the SPDM daemon changed nothing, a busy host computer did (59 late per 1,000 against 1–6 when quiet). The fix is explicit 4 s timeouts in failover stories and a warning when the host is busy. (5) A part plugged into a lane the BMC already knows was never discovered; the story restarts the BMC first.

## Deviations from the plan
- Two local bmcweb patches (0005, 0006) for SSE: the plan allowed "a local bmcweb registry patch if needed"; the watcher patch was not foreseen (LOG.md, ADR 0021). Nothing was posted upstream.
- Coordinator, not the leak daemon, announces `Environmental.1.1.*` ids (daemon events have no Redfish id in the journal).
- Flagship order: the leak act comes before the BMC restart (one lost stream after a restart was seen once and not reproduced).
- **Failover 3/3 criterion**: first met for e02, hbm-error-cable-cut, e03 and path-switch; `three-lane-failover` passed only 4 of 6 runs. Nurul asked for it to be fixed before closing: two bench-side causes (a report sent to an I²C lane pldmd had not finished discovering; one failed first `SetupEndpoint`), fixed without an image change, then **6/6** passes and a re-run of six other multi-lane stories (all pass). Details in VERIFY.md.
- Variant images (unfixed, nobindfix) were not rebuilt; P04 evidence for e10u and forged-part-refused-unfixed stands.
- Cloud: 1 VM session, about 1.6 h, ≈ $0.31 of the $1.6 cap (5 BitBake builds, the first 23 min).

## Known limits and honest labels
Emulated, not real hardware. Cooling unit: **simulator** (no real CDU physics or timing). Power-off: a **request** to the real state manager; no effect on a host is claimed. Redfish LeakDetection: **prototype**, depends on unmerged change 94207, and reports every active detector as Critical (it has no level). Edge and reaction times are emulator times. SSE ids must exist in bmcweb's registries. The leak/valve/pump poll is our simplification (a real unit would push its own events). Post-quantum and enforcement by firmware update remain as in P04/P07.

## Next phase preview
P06 (Shield, hardening): authentication-boundary prober, key-hygiene scanner, posture self-check. Open items carried: hot-plug re-discovery (P08), the open SSE-after-restart observation, and the pldmd report gate (repo stays private).
