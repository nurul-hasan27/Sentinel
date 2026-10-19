# P01 · Demo spine — REPORT

## For a manager (plain words)
We built the engine that lets anyone watch the system work, step by step, without trusting a slideshow. You write a short story ("start the BMC, ask it a question, read a gauge"), run it, and the terminal or a web page shows every message as it really happened inside the emulated BMC, in plain words or engineering detail. The same run is saved and replays identically. All of it runs on the laptop with the firmware image built in P00, so the demo costs no cloud time. Two stories work live today: "Hello, BMC" and a restart-and-recover check. Everything is emulated, and six more console screens are still to come.

## What was built vs reused
| Item | Status | Where |
|---|---|---|
| Trace schema v1 + validator, block manifests, story validator, runner, run bundles, CLI | built (ours) | orchestrator/sentinel/, orchestrator/schemas/ |
| Probes: serial console, QEMU control (QMP), journal, D-Bus, Redfish GET | built, wrapping reused tools | orchestrator/sentinel/probes.py |
| Four blocks: bmc-boot, bmc-reboot, redfish-get, sensor-read | built (all exercised live) | blocks/ |
| Terminal UI (Textual) | built; replay tested, live mode not run end to end | orchestrator/sentinel/tui.py |
| Web console: scenario picker, journey player, evidence, composer | built (basic); 6 canvas screens PLANNED | console/ |
| QEMU, OpenBMC image, Textual, FastAPI, React, React Flow, Playwright, asciinema format | reused | docs/reuse-register.md |

## Evidence
evidence/P01/: boot.txt (40–46 s boot on the Mac), run-hello-bmc/ and run-reboot-check/ (real run bundles), validate-run.txt, validator.txt, pytest.txt (34 passed, 1 live test run separately), playwright.txt (8 passed), shots/ (live vs replay journey). Details: VERIFY.md.

## What it took
- The biggest risk, whether the Mac could run the image, turned out better than the cloud VM (40 s vs ~86 s to login).
- The stock board has no hardware sensors, so the "sensor" block reads the BMC's own health metrics.
- A screenshot comparison caught a real UI bug (diagram zoomed on two nodes); an independent verifier caught a path-traversal gap in the server. Both fixed.
- A noisy D-Bus mapping rule and a Textual markup crash on real data were fixed along the way (LOG.md).

## Deviations from the plan
See PLAN.md "Amendments": SSE probe deferred (endpoint absent on our image), sensor block reads D-Bus metrics, `wait_until`, web Next button and `run --speed` deferred. Confirmed by Nurul 2026-10-20. Deferred items and the image wishlist (SSE route, sensors) are in docs/BACKLOG.md and must be picked up by the owning phase plans.

## Known limits and honest labels
Emulated, not real hardware; timings are for an M1 Mac. Planned: bug-vs-fix, break-it, what-it-took, impact, data contract, presenter screens; wire probe and tshark cross-check (P02). No Redfish event stream: HTTP GET only.

## Next phase preview
P02 · Signal lanes: an emulated accelerator sends error reports over MCTP (serial lane first), the lane manager fails over, and our decoder is cross-checked against tshark (tshark runs on the cloud VM). Needs: a plan, and some VM hours for builds with libpldm/libcper.
