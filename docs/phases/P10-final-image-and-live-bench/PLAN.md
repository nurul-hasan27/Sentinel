# P10 · Final unified image, full rerun, organised data, live cloud bench — PLAN

Status: approved 2026-11-03 (marker), Amendment 1 added 2026-11-03   ·   Date: 2026-11-03
Decisions already given by Nurul in chat (2026-11-03), recorded here so they are part of the plan he approves:
1. pldm stays on the proven pin (s19 line, pldm 71b1b2b); the Gerrit-series image (s20/s21) stays on research branch `p07h-r3-pldm-series`.
2. Build the twin pair (default + hardened) from one source commit.
3. Include the memory-bound ledger fix (P09 Amendment 1).
4. Website: always-on status page (Option B): when the cloud bench sleeps, visitors see "sleeping" and the static replay, not a browser error.
5. Firewall: Nurul runs the Azure NSG commands himself; Claude says which ports and when.
Approving this PLAN with the approval command is also the approval of the ledger fix (the amendment file's own marker form does not exist in the approval script; this plan carries it).

## 1. In plain words
We build **one final pair of images** (normal and hardened) from one clean commit, run **every block check and every story from those images only**, and keep the results in a clean, regular folder layout so a new, better-looking interface can be built on top of them. Then we put the images on the cloud VM and add a **live-run page**: your browser asks, the cloud bench runs the real story in the emulator, and the page draws the whole path (browser → cloud → runner → block → emulated BMC → back) with plain and engineering explanations, the same way the replay does today. When the VM is asleep the site says so and offers the saved replay. Everything stays labelled "emulated, not real hardware".

## 2. Scope
In scope:
- **Image:** re-apply the ledger fix (commit 7f60646, reverted on main by 35d7360) and build `p10` default and `p10-hardened` on the VM from one tagged commit; manifests (package list, sha256, git sha) saved.
- **Rerun:** all 100 story files and all block unit tests, from the p10 images only (default; hardened for the stories that have a hardened form and for the three flagships); resumable runner; every attempt recorded.
- **Organised data:** a stable "run record" for every run, a catalog (stories, blocks, features, nodes, images, evidence map) and JSON Schemas, as static files, plus a data guide for the UI design.
- **Console data refresh:** replay data, fixtures and the existing screens pointed at the p10 runs (no visual redesign yet).
- **Status page + live run:** cloud-bench status check with graceful states; live-run flow diagram; install on the VM; end-to-end tests including "VM off".
Out of scope (and why):
- The new visual design of the console and terminal UI: Nurul is designing it; it is a separate phase after this one. P10 delivers its data.
- Real hardware, the I²C stall root cause, CVE reachability, the pldm series in the main image, posting anything upstream: unchanged, not part of this phase.
- Starting/stopping the VM from the public page (needs cloud credentials on a public site; not safe). The page tells visitors the bench is sleeping and who to ask.
- A new full 24 h soak is **optional** (question 1). Without it the soak claim stays "pre-check passed, full soak not rerun".

## 3. What already exists (research summary)
| Need | Found | Decision | Reason |
|---|---|---|---|
| Ledger fix | branch p09-f1-ledger-rotation / commit 7f60646 (reverted on main by 35d7360); unit tests and a 10-min pre-check passed; shortened soak failed on unrelated update/attest steps with Coordinator +1.48 % over 50 boots (P09 AMENDMENT-1, LOG) | reuse (re-apply) | Nurul's decision 3; claim limited to what the checks showed |
| Image build | bench/build-image.sh, bench/rebuild-and-fetch.sh, hardened variant via SENTINEL_VARIANT; s19 / s19-hardened built 2026-11-01 | reuse | proven path |
| Evidence runner | bench/run-story-evidence.sh (clean-tree check, valid-bundle check, bundle copy) | modify (wrap in a resumable queue; no change to its checks) | |
| Run bundle | trace.jsonl (schema sentinel.trace/v1, has plain + engineering text per event), result.json, env.json, summary.md, ledger.*, journal.jsonl, pcap, cast | reuse as the raw layer; add a derived `record.json` | no loss of raw data |
| Live server | `sentinel serve`, demo_auth (viewer/operator), scripts/demo-server (install.sh, Caddyfile, vm.sh); `/api/health`; dry run on the Mac only | modify | never run on the VM yet |
| Replay screens | console StoryRun, Journey, Present, Compare … (fast Playwright 32) | reuse | live page reuses them |
| Status page hosting | any static host (GitHub Pages / Azure Static Web Apps / Cloudflare Pages); the static replay build `make demo-static` already exists | integrate (host chosen and deployed by Nurul) | no new service of ours |
| Caching/proxy for HTTPS | Caddy (already in scripts/demo-server) | reuse | |
Open upstream work to coordinate with: none for this phase.

## 4. Design
**4.1 Images.** One commit `X` on main (clean tree). Tag `p10-src`. Build default and hardened on the VM; fetch to bench/.cache as `evb-ast2600-p10` and `evb-ast2600-p10-hardened`; save manifests to `evidence/P10/images/` (package list, sha256, git sha, build log tail, lrzsz absent, ledger fix present by symbol check).

**4.2 Rerun layout (raw + derived).**
```
evidence/P10/
  images/<image>/manifest.json
  runs/<story>/<image>/<attempt>/        raw bundle copy (trace.jsonl, result.json, env.json, ledger*, journal.jsonl, *.pcap, terminal.cast)
                                         record.json   derived, one file per run (schema below)
                                         logs/         journal split per unit (pldmd.log, coordinator.log …), summary.plain.md, summary.engineering.md
  index/runs.json  stories.json  blocks.json  features.json  nodes.json  images.json  evidence-map.json
  schema/*.schema.json
  QUEUE.json  resumable queue state (planned, done, failed, attempts)
```
`record.json` (version 1): run id, story id/title/hash, image id/sha/git sha, started/ended, result (ok, failed step, error text), steps[] (n, block id, plane, title_plain, plain, detail_eng, status, t_ms, nodes touched, probes, key outputs, links to raw files), metrics[], flow {nodes[], edges[], per step which edge fired}, assertions[], attempts. Plain and engineering text are two separate fields on purpose (for the redesign). Derived only from the raw files in the same folder; a checker recomputes it and fails on any difference.

**4.3 Live path (what the diagram shows).**
```mermaid
flowchart LR
  B[Browser] -- HTTPS + login --> C[Cloud bench API]
  C --> R[Runner]
  R --> Q[Emulated BMC + devices]
  Q -- probes --> R
  R -- trace events (WebSocket) --> B
```
States the page handles (each with its own message and a "view the replay instead" button): checking · sleeping (VM deallocated or unreachable) · waking/booting (bench up, console not ready) · online · login needed · viewer (read-only) · run refused · run starting · streaming · run finished · connection dropped mid-run · server error · timeout. A small `status.json` (written by `vm.sh up|down`, published by Nurul) can say "sleeping since …" explicitly; without it the page decides from a probe with timeouts.

**4.4 Interfaces.** New read-only API paths `GET /api/v2/catalog/*` and `/api/v2/runs/<id>/record` (same files as the static layout); existing `/api/health` extended with `{bench:"online", image, git, up_since}`; CORS only for the status page origin (config). Nothing writes to disk on a viewer request.

**4.5 Ports (Nurul opens, nothing opened by Claude).** 443/tcp (Caddy, HTTPS) from the allowed address range, and 22/tcp for SSH (already open from your range). The console itself stays on 127.0.0.1:8765. A DNS label for the VM's public IP (changes at each start) is recommended; command given when the VM is ready.

## 5. Blocks delivered
None new. Existing blocks run unchanged. (If the rerun exposes a block gap, it is logged and handled by amendment, not silently.)

## 6. Tasks in order (one commit each, own check)
1. **Freeze the source.** Re-apply 7f60646 on main, run `make test`, C++ sanitizers, console tests; tag `p10-src`. — check: tests green; `git status` clean.
2. **Build the twin pair on the VM** (about 1.5 VM h) and fetch; manifests. — check: both images boot; smoke; manifest says ledger fix present, lrzsz absent, pldm pin 71b1b2b.
3. **Run record exporter + schemas + checker** (`bench/export-record.py`, tests). — check: unit tests; recompute-equals-stored on 20 old bundles.
4. **Resumable rerun queue** (`bench/run-all-evidence.sh`, QUEUE.json, per-attempt copies, no hidden retries: at most 3 attempts per story, all kept, flakes listed). — check: dry run of 5 stories.
5. **Full rerun on the Mac bench** (and part on the VM bench in parallel to cut time): 100 stories on default, hardened subset, 3 flagships hardened; block tests. — check: queue complete; each story has a result; failures are reported, not hidden.
6. **Catalog + evidence map** generated from the p10 runs only. — check: checker; every number in docs/reports links to a p10 run (or is marked "older image").
7. **Console data refresh** (replay data, fixtures, screens read from the new layout; no redesign). — check: tsc; fast + static Playwright against p10 data.
8. **Status page + graceful states** with a mock bench for tests (all 13 states). — check: Playwright state tests.
9. **Cloud bench install on the VM** (push images, install service, Caddy), then **Nurul opens the ports**; health, login, one live run from the Mac through HTTPS. — check: live story streams; viewer cannot start a run.
10. **Live-run page + flow diagram** reusing replay components, with live events; "VM off" drill (deallocate, load page, see the sleeping state, replay link works). — check: Playwright live + drill; screenshots saved.
11. **Report, verifier, close.** REPORT.md, VERIFY.md with real output, independent verifier subagent, STATUS, cost ledger, tag `phase-10-done`. STOP.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion | Evidence |
|---|---|---|---|
| Source frozen and tested | `make test`, sanitizers, console tests | all green, output pasted | evidence/P10/checks/ |
| Images from one commit | manifests | same git sha in both; sha256 recorded | evidence/P10/images |
| Ledger fix present | symbol/behaviour check + unit tests | present in both; claim limited to checks run | VERIFY.md |
| Rerun complete | QUEUE.json | 100 stories × default + hardened subset: each has result; counts of ok/failed/flaky reported | evidence/P10/runs |
| Only new image | env.json image sha | every run's image sha is a p10 sha | index/runs.json |
| Records exact | checker | recompute equals stored for all runs | evidence/P10/checks |
| Catalog complete | checker | every story, block, feature, node listed; evidence map has no dangling link | index/*.json |
| Console on new data | Playwright fast + static | all pass (count reported) | evidence/P10/checks |
| Status page | Playwright with mock bench | 13 states reachable, each shows its message and the replay link | evidence/P10/checks |
| Live bench on the VM | live run through HTTPS | story streams, trace saved, same ledger check passes; viewer refused to run | evidence/P10/live |
| VM-off drill | deallocate, load page | "sleeping" shown, no browser error, replay works | screenshots |
Anything not met is written as "not met" in REPORT.md.

## 8. Demo story for this phase
No new story. The audience sees: the status page ("cloud bench: online/sleeping"), a live run of an existing story with the path diagram, the same run replayed from the saved record, and the sleeping state after the VM is switched off.

## 9. Documentation outputs
docs/DATA-GUIDE-v2.md (for the UI design: files, fields, examples), schemas, ADR (run record and catalog layout; status page without cloud credentials), docs/DEMO-LIVE-SERVER.md updated (ports, states, drill), block READMEs unchanged, devlog, LOG.md, VERIFY.md, REPORT.md, reuse register, upstream status (unchanged).

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Ledger fix breaks a story or the update/attest steps seen in the shortened soak | medium | log, fix once; if not fixed in 2 attempts report and ask (revert stays possible) | 0.5 day |
| Known flakes (I²C three-lane stall, about 55 % of three-lane runs earlier) | high | at most 3 attempts per story, all attempts kept and flagged, never hidden | built into queue |
| Rerun takes longer than 8 h on one bench | medium | second bench on the VM in parallel | – |
| Hardened first-login path differs per story | low | existing `shield/first-login` handling | – |
| VM public IP changes per start; carrier NAT breaks single-IP rules | high | DNS label; Nurul keeps the /16 rule | – |
| Browser cannot tell "VM off" from "blocked" | certain | message says "sleeping or unreachable"; `status.json` makes it explicit when published | – |
| Status page host choice delays the drill | low | local mock host for tests; real host is Nurul's deploy step | – |

## 11. Effort and cloud cost estimate
About 4 to 5 working days (image 0.5, exporter and queue 1, rerun mostly waiting 1, catalog and console data 0.5–1, status page 0.5, live path and drill 1–1.5, report and verifier 0.5). Machine time: about 8 to 10 h of runs (Mac bench, part on the VM). VM about 8 to 10 h including the image build and the live drill: about **$1.5 to $2** at $0.19/h. A full 24 h soak on the VM would add about $4.6 (not planned).

## 12. Questions for Nurul
1. **Soak on the new image?** (a) No new soak: report "growth fix: unit tests and pre-check passed, full soak not rerun" (default, $0). (b) 24 h soak on the Mac after the rerun (free, one bench busy for a day). (c) on the VM (about $4.6).
2. **Domain for HTTPS?** With a domain you own, Caddy gets a real certificate; without one the browser shows a certificate warning. Which?
3. **Where will the status page and replay be hosted?** (GitHub Pages / Azure Static Web Apps / other). I only prepare the build and instructions; you deploy.
4. **Hardened subset:** run every story on hardened too (about 100 more runs, +5 h), or only the 13 stories with a hardened form plus the 3 flagships (default)?
Approve with the approval command for P10 (it also approves the ledger fix as stated above).

## Amendment 1 (2026-11-03, on Nurul's instruction in chat: "only run the important stories ... no need to run all ... if the outcome will not change")
Answers to the plan's questions: soak (a) none; HTTPS via Azure's free DNS label (`<name>.<region>.cloudapp.azure.com`); status page and replay hosted on Vercel (connected to this private repo by Nurul); hardened subset = the 13 stories with a hardened form plus the 3 flagships.
**Reduced rerun (replaces plan tasks 5 and the "100 stories" criterion).** Rule: rerun a story only if its outcome could differ in p10. The p10 images differ from s19 only in what `git diff 208c672..p10-src -- daemons meta-sentinel patches` shows: the Coordinator ledger (coordinator, ledger, main, witness) and the exporter metrics page (OpenMetrics fix); the pldm pin, kernel, patches, packages and hardening are unchanged. So the rerun set is the stories that touch the ledger/Coordinator (restarts, tamper, witness, holds, permits, updates, BMC restarts, failover), the exporter stories, the three flagships, a few one-per-plane canaries, and the 13 + 3 hardened ones. List: `RERUN-SET.yaml` (37 default + 16 hardened). The other stories (the `carried` list) are NOT rerun; the catalog marks each of them "evidence on s17/s19, not rerun, reason: code path unchanged" and never claims they ran on p10. Acceptance "every run's image sha is p10" now applies to the rerun set only.
Also added to task 2: the Ledger memory test (`Ledger.MemoryDoesNotGrowWithTheNumberOfEntries`) is skipped on the Mac (no heap statistics); it is run on the VM (Linux, glibc) during the image build session.
Frozen source checks 2026-11-03 (evidence/P10/checks): make test 696 passed / 2 skipped (first run had 25 pytest temp-directory errors, unexplained, disk 98 % full; rerun green); C++ sanitizers 161 passed + 1 skipped (the memory test) ; console tsc 0, Playwright 32 passed.

## Amendment 2 (2026-11-04, made by Claude during the build; ACCEPTED by Nurul in chat on 2026-11-04: "mark the p10 as closed")
1. The 3 hardened flagships (`bad-night-in-the-rack`, `flagship-rack-day`, `flagship-update-under-fire`) are dropped from the hardened set. Nurul's answer to Q4 was "13 + 3 flagships". Reasons: `bad-night-in-the-rack` had a setup mistake and never ran on hardened (so "no hardened form" is NOT shown for it); the other two log in as root over SSH, which the hardened image refuses by design. They stay in the default set and are listed as a limit.
2. `e24b-satellite-restart-and-holds` has 4 attempts, 1 pass (attempt 4), not 3. The first 3 failed on a 120 s satellite boot budget on a loaded Mac; the 4th ran on an idle Mac via `QUEUE_MAX_ATTEMPTS`. Report as 1 of 4.
3. Live check of all 100 stories on the VM (was: a sample). Result 15 live-ready, 85 replay-only.
4. Scope not done: console/server API v2 (plan 4.4) and rebuilding the replay site from p10 runs (task 7). The replay site still uses the 14 curated bundles from P04-P09.
