# How to run everything (terminal and website)

**EMULATED · NOT REAL HARDWARE.** Final image pair: `evb-ast2600-p10` (default) and `evb-ast2600-p10-hardened`.

## A. Terminal (on the Mac, from the project folder)
| What | Command |
|---|---|
| Start / stop the emulated bench | `make bench-up` / `make bench-down` |
| Basic health check | `make smoke` |
| List blocks | `.venv/bin/sentinel blocks` |
| Check a story is arranged correctly (no run) | `.venv/bin/sentinel validate stories/hello-bmc.yaml` |
| Run one story live in the terminal (steps appear as they happen) | `.venv/bin/sentinel run stories/hello-bmc.yaml` |
| Run a flagship | `.venv/bin/sentinel run stories/flagship-rack-day.yaml` |
| Replay a saved run in the terminal | `.venv/bin/sentinel replay evidence/P10/runs/hello-bmc/evb-ast2600-p10/attempt-1` (add `--eng` for engineering text, `--speed 5`; run folders are listed in `evidence/P10/index/runs.json`) |
| Full-screen terminal UI, live or replay | `.venv/bin/sentinel tui stories/hello-bmc.yaml` / `.venv/bin/sentinel tui --replay <run folder>` |
| Check all saved p10 records | `.venv/bin/python bench/check-records.py evidence/P10/runs` |
| Unit tests | `make test` |

## B. Website
| What | Command |
|---|---|
| Replay-only copy (no server; opens from a folder) | `make demo-static`, then `cd build/demo-static && python3 -m http.server 8802`, open http://127.0.0.1:8802 |
| Live console on the Mac (can start runs) | `make console`, open the address it prints |
| Public site folder for Vercel | `make site BENCH_URL=https://<name>.<region>.cloudapp.azure.com`, then commit `site/` |
| Browser tests of the replay copy | `make demo-static-test` |
| Browser tests of the live console | `cd console && npx playwright test` |

## C. Refresh data after new runs
`python3 bench/build-catalog.py` then `python3 scripts/make_bundles.py` then `python3 scripts/gen_console_facts.py` then `make demo-static`.
All numbers on the site come from `evidence/P10/index` through `console/src/content/p10.generated.ts`.

## D. Using the replay page
Open Stories > Journey player (or any story's "Replay"). Play, step with the arrow keys, or click a step number. The diagram lights the sender box, the receiver box and the arrow in the direction the message went. Hover an arrow or a box to read "Step N: what happened".
