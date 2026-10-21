# P06 · Shield (H1–H7) + carried items — PLAN

Status: DRAFT (waiting for Nurul's approval)   ·   Date: 2026-10-21

## 1. In plain words
P06 asks a hard question of our own emulated BMC: *how easy is it to get in, and what would an attacker find lying around?* It adds five checks you can run as story steps: a **sweep of every web page** to see whether each one asks for the right level of login; a **look at the IPMI-over-network door** (the one with a known, still-unfixed weakness) and proof that switching it off closes it; a **first-login check** (does the factory password have to be changed?); an **exposure and posture score** (which doors are open, graded against a public hardening checklist); and a **bad firmware package test** (does the BMC refuse a broken or unsigned image?). Two background tools complete the picture: **fuzzing** of the firmware-package readers and a **daily CVE watch** over the image's parts list. Everything runs against the emulated BMC; findings about open-source gaps are described, never exploited.

## 2. Scope
In scope (inventory IDs): **H1** auth-boundary prober · **H2** key-hygiene scanner and CVE-2026-16141 handling · **H3** forced password change at first login · **H4** exposure self-check · **H5** IPMI-over-LAN off + posture audit · **H6** firmware-image verification and fuzz suite · **H7** SBOM + CVE watch (including the automated scan moved from P00, ADR 0002).
Also here (small carried items, from BACKLOG): investigate the one lost event stream after a BMC restart (P05 observation); raise the E01 default acknowledgement timeout if the data says so.
Out of scope (and why):
- **Writing our own fix for CVE-2026-16141.** The sole maintainer is working on it (public advisory: "fix in progress"); the net-ipmid code is moving repositories (Gerrit 80540/80543). We *detect* and *mitigate by configuration*, and watch Gerrit.
- Posting anything to Gerrit, the mailing list or GitHub advisories without Nurul's go (see question 1: the reporting rules changed on 2026-09-11).
- Exploit code. The default-key block shows the weak constant and the open port; it does not attack anything.
- Hot-plug lane re-discovery (P08). Real firmware update flows (P07): `shield/bad-image` only checks that bad packages are refused at the door.

## 3. What already exists (scout 2026-10-21, read-only, Gerrit via REST; our own image probed the same day)
| Need | Found | Decision | Reason |
|---|---|---|---|
| H1 route → privilege map | bmcweb `redfish-core/include/registries/privilege_registry.hpp` (generated from DMTF Redfish_1.5.0_PrivilegeRegistry.json); 273 `.privileges(` calls in `redfish-core/lib`; overrides in event_service.hpp, redfish_sessions.hpp, account_service.hpp, features/*; unauthenticated allowlist `include/authentication.hpp:217`; role→privilege `redfish-core/include/privileges.hpp:223-239` | **new tool** over existing data | Nothing upstream sweeps every route as every role |
| H1 existing probes | openbmc-test-automation `redfish/account_service/test_redfish_privilege_registry.robot` (hand-picked URIs); DMTF Redfish-Protocol-Validator (BSD-3) checks one privilege-mapping case; bmcweb unit test `privileges_test.cpp` | **reuse as baseline** | We compare our sweep with the validator's one check |
| H1 in-flight (coordinate, do not duplicate) | Gerrit 93062 privilege tests; 89414 PrivilegeRegistry endpoint (ps16); auth fixes 95164/95148/95150, 91076, 94019, 92320, 91970 | **coordinate** | Our prober can be the evidence for these changes |
| H2 CVE-2026-16141 | NVD "Awaiting Analysis"; `auth_algo.hpp:119` still `userKey = {"0penBmc"}` at phosphor-net-ipmid HEAD 1d6c85f; no fix on Gerrit; sibling CVE-2026-16140; vendor "fix in progress" | **watch + detect + mitigate by config** | Maintainer owns the fix; repo move pending |
| H2 image secrets | public "insecure" signing key `meta-phosphor/recipes-phosphor/flash/files/OpenBMC.priv`; root password hash `phosphor-defaults.inc:165`; dropbear host keys generated at first boot (**verified on our image: files dated at boot**); bmcweb self-signs its certificate at runtime | **reuse gitleaks (MIT) + custom rules** | Neither gitleaks nor trufflehog knows OpenBMC defaults |
| H3 forced change | bmcweb enforces it already (`PAM_NEW_AUTHTOK_REQD` / D-Bus `UserPasswordExpired` → ConfigureSelf only, `include/dbus_privileges.hpp:63`); user-manager treats `sp_lstchg==0` as expired; design doc `docs/designs/expired-password.md`; **our image: root `PasswordChangeRequired: False`, never expires (probed)** | **modify**: one line `passwd --expire root` in a hardened-image bbappend | Everything else exists. In-flight: 90598 PasswordChangeRequired (Vijaysankar Ravi, ps21), 94111/94121, 92993, 95819 |
| H4 exposure | upstream doc `network-security-considerations.md` lists 22, 443, 2200, 5355, 427, 623; phosphor-srvcfg-manager manages ipmi-net, bmcweb, ipmi-kcs, ikvm, console, dropbear; Redfish NetworkProtocol maps only SSH, HTTPS, IPMI, NTP. **Our image (probed): sockets for bmcweb, dropbear (22), phosphor-ipmi-net (623), obmc-console-ssh (2200), avahi, plus systemd varlink sockets** | **new thin checker** (live `ss` vs documented list vs Redfish) | OTA's `test_bmc_network_security.robot` gives ideas |
| H5 IPMI off | distro include `meta-phosphor/conf/distro/include/phosphor-no-ipmi-rmcp.inc` drops phosphor-ipmi-net; runtime: Redfish PATCH `IPMI.ProtocolEnabled` or srvcfg. **Our image: IPMI ProtocolEnabled true (probed)** | **reuse the include** in the hardened image; read back via Redfish | Posture sources: CISA/NSA "Harden BMCs" info sheet (2023-06-14) is the best public checklist; no CIS/OCP/DMTF BMC posture standard found (UNVERIFIED) |
| H6 image verification | `phosphor-bmc-code-mgmt` `bmc/image_verify.cpp` (MANIFEST, MANIFEST.sig, publickey.sig); meson `verify-signature` defaults on, **but the Yocto recipe's PACKAGECONFIG default only has `software-update-dbus-interface`: signature checking looks OFF in the default image (UNVERIFIED; confirmed in task 2)** | **modify**: enable `verify-signature` in the hardened image | If confirmed, a headline finding. In-flight: 95704, 95709 (mahalakshmik-1) |
| H6 fuzzing | libpldm has fuzz targets (`tests/fuzz/fuzz.c`: firmware-update package decoder; FD responder; `docs/fuzzing.md`); pldm's own `fw-update/package_parser.cpp` and code-mgmt's `common/pldm/pldm_package_util.cpp` have none; bmcweb is in OSS-Fuzz (since 2026-08-25); none for libpldm / net-ipmid. Mac: Apple clang has no libFuzzer; Homebrew LLVM 23.1.2 builds `-fsanitize=fuzzer,address` | **reuse** libpldm targets; **new** small harnesses for pldm `package_parser.cpp` and the image MANIFEST reader | Time-boxed local runs, not a farm |
| H7 SBOM/CVE | Bootlin `sbom-cve-check` (GPL-2.0, v1.3.5) reads SPDX 3.0; backends: fkie-cad NVD mirror or CVEProject `cvelistV5` (zip 609 MB, hourly deltas); already in OE-core (`sbom-cve-check.bbclass`); our P00 SBOM: 690 packages, CPE/purl on 465, `evidence/P00/image.spdx.json`; NVD API 5 req/30 s without key | **reuse sbom-cve-check** with `cvelistV5`, offline mode; **new** adapter to events | Fits the laptop (21 GiB free) |
Open upstream work we must coordinate with (people and changes, no contact made): Vernon Mauery (net-ipmid owner, repo move 80540/80543); Ed Tanous and Gunnar Mills (bmcweb, OSS-Fuzz); Vijaysankar Ravi (password expiry, auth); Ratan Gupta and Ravi Teja (user-manager); Andrew Jeffery (libpldm); Gunnar Mills and others (code-mgmt); mahalakshmik-1 (image_verify).

**Security process changed on 2026-09-11 (OpenBMC docs 8db3b71, fdad187):** reports go in as a **GitHub draft security advisory** on the affected repository; the openbmc-security list is only for escalation; and issues **"discovered with AI-assistance" must not be reported through that process** (fixes go through normal Gerrit); an open docs change (89452) documents an AI-coding-assistant policy. This directly affects the planned pldmd report (D-010) and the SPDM findings. Question 1.

## 4. Design
- **Two image variants (same layer, one switch).** `default` (= the P05 image, nothing changed; the bench keeps using it) and `hardened` (P06): `passwd --expire root`; IPMI-over-LAN not installed (`phosphor-no-ipmi-rmcp.inc`); code-mgmt `verify-signature` enabled and, if the scan shows it, other defaults tightened. Shield blocks run against both, so every result is a before/after, same style as P04's bug-vs-fix.
- **Prober (host, Python):** (1) *static*: parse `BMCWEB_ROUTE(...)` + `.privileges(...)` from the bmcweb sources at our pin into `route-table.json` (route, methods, privilege set; overrides handled by a small hand-checked list, each with a source line); (2) *live*: create test users on the emulated BMC (Administrator, Operator, ReadOnly) through Redfish AccountService, request every concrete route (collections expanded from live data) as anonymous and each role with each method it declares (GET read-only; writes only to a harmless, reversible allowlist, everything else sent with an empty body so it cannot change state), and compare the status with the expectation (401 / 403 / 2xx-4xx-not-401-403). Output: a table of every disagreement.
- **CI gate:** `make shield` runs the prober against a recorded mock of the route table with a deliberately broken route (anonymous gets 200 on a privileged route) and **fails**; the same command on the real emulated BMC passes or lists findings. Mock + live both in the tests.
- **Default-key block:** reports (a) the build pin's `auth_algo.hpp` constant by scanning the image's net-ipmid binary for the default string (static, no network attack), (b) whether the IPMI port answers, (c) after `PATCH IPMI.ProtocolEnabled=false` or on the hardened image the port is closed. No RAKP exchange is performed.
- **Posture:** a JSON checklist (id, public source, check command, weight) mapped item by item to the CISA/NSA sheet and upstream docs; score = weighted pass rate; printed per item with the evidence line. Honest label: "our checklist, not a certification".
- **Bad image:** uploads a package to `UpdateService` (Redfish multipart/ `SimpleUpdate`) in five forms: truncated, one bit flipped, unsigned, signed with the wrong key, oversized; success = rejected with a reason and the BMC stays healthy (Redfish + services still answer, no restart). Package builder = small script over a known-good image tar (no firmware is flashed: the Coordinator `firmware.activate` stays a decision, as in P05).
- **Fuzz (Mac, Homebrew LLVM):** libpldm firmware-update package decoder (existing target), pldm `package_parser.cpp` (new harness), image MANIFEST/signature reader (new harness). Per target 30 minutes, seed corpus from the known-good package. Crashes are minimised and written to `docs/private/` (gitignored); tracked docs get counts only.
- **CVE watch:** `shield/cve-watch` runs sbom-cve-check on the image SBOM with a local cvelistV5 copy, diffs against the previous run, and emits one trace event per *new* finding (package, CVE, severity, fixed-in); a daily wrapper (`make cve-watch`) writes the diff file. Ledger entries are an option (question 7).
- **Trace nodes to add (docs/nodes.yaml):** `prober`, `route-table`, `ipmi-net`, `posture-checker`, `update-service`, `image-verifier`, `cve-feed`.
- **Carried items:** (a) SSE-after-restart: reproduce with a loop (reboot, wait, leak) up to 10 times; if reproducible, find the cause in bmcweb's watcher (inotify position/`IN_MODIFY` handling) and extend patch 0005 or record it as an upstream observation; (b) E01 timeout: run E01 ×3 at 1.0 s and 2.0 s on a quiet host and keep the data-backed default.

```mermaid
flowchart LR
  S[bmcweb sources at our pin] -->|parse| T[route-table.json]
  T --> P[prober]
  P -->|anon / ReadOnly / Operator / Admin| B[emulated BMC<br/>default or hardened]
  B --> R[findings table]
  C[posture checklist] --> K[posture checker] --> B
  U[bad packages] --> B
  SB[image SBOM] --> V[sbom-cve-check + cvelistV5] --> E[events]
```

## 5. Blocks delivered
| Block id | Kind | Params | Requires → Provides | Status target |
|---|---|---|---|---|
| `shield/probe-routes` | check | image (default/hardened), roles, methods, expect_findings | bmc.running → routes.probed | built (static map: prototype if overrides are hand-listed) |
| `shield/rakp-default-key` | check | expect (present/absent), mitigate (none/redfish-off) | bmc.running → ipmi.checked | built (detects; never attacks) |
| `shield/first-login` | check | expect_forced (bool), new_password | bmc.running → password.checked | built |
| `shield/exposure` | check | expect_extra_ports | bmc.running → exposure.checked | built |
| `shield/posture` | check | image, min_score | bmc.running → posture.scored | built (our checklist, not a standard) |
| `shield/bad-image` | stimulus + check | form (truncated/bitflip/unsigned/wrongkey/oversized), expect_rejected | bmc.running → image.refused | built (no flash is written) |
| `shield/cve-watch` | observe | sbom, since | – → cve.watched | built |
Each with README (from docs/templates/BLOCK.md) and `tests/`.

## 6. Tasks in order (each: one commit and its own check; VM sessions marked **VM**)
Part A — Mac only:
1. Facts and contract: update PROJECT_BRIEF (new security process, CVE status), record the security-process question; new trace nodes; schema nothing new. Check: contract test green.
2. Baseline on the P05 image (default): ports, services, IPMI, root password state, image-verification state (`strings`/D-Bus on the BMC: is MANIFEST.sig checked?) → `docs/phases/P06-shield/BASELINE.md`. Check: file with raw output; the "signature check off?" question answered with evidence.
3. H1 route table: parser + `route-table.json` from the sources at the pin, with source line per override. Check: unit tests; table has ≥ 250 routes; spot-check 10 against the source.
4. H1 prober + `shield/probe-routes` + CI gate (`make shield`, mock with broken route). Check: mock run FAILS naming the broken route; live run on default image produces the findings table (safe methods only).
5. Fuzz tooling: Homebrew LLVM (needs OK), build the three harnesses, seed corpora. Check: each harness runs 60 s without error on the known-good seed.
6. H7: sbom-cve-check + cvelistV5 (needs OK to download), run on the P00 SBOM, adapter to events, `shield/cve-watch`. Check: report of findings for 690 packages; diff run twice = no new events.
7. H2 scanner rules (gitleaks + custom: default hash, OpenBMC.priv fingerprint, baked keys) and `shield/rakp-default-key` (static + port checks). Check: scanner flags the known default on the default image rootfs; block unit tests.
Part B — image and live:
8. Hardened variant: bbappends (`passwd --expire root`, no-ipmi-rmcp include, `verify-signature`), bench support for forced password change (`shield/first-login` changes the password and updates the bench credentials for that run). Run `build-image.sh parse` first.
9. **VM session(s):** build `hardened` (and re-export the default rootfs tarball + SBOM for tasks 6–7); copy to Mac; record sizes; deallocate. Check: image boots; `GET .../Accounts/root` shows `PasswordChangeRequired: true`; port 623 closed; `verify-signature` active.
10. Blocks `shield/exposure`, `shield/posture`, `shield/first-login`, `shield/bad-image` + package builder; stories E15–E18 and the flagship-style `shield-before-after`. Check: `sentinel validate`; unit tests.
11. Fuzz runs: 3 targets × 30 min (one at a time, Mac quiet), crash triage → `docs/private/`. Check: run logs with exec counts; counts of unique crashes in tracked docs only.
12. Carried: SSE-after-restart loop; E01 timeout data; then live runs from a clean tree on both images; P01–P05 regression on the **default** image and a smoke subset (E01, E12, flagship) on the hardened image; `make verify P=06`; verifier subagent; REPORT.md; STATUS; STOP.

## 7. Verification and acceptance
| Check | Command / story | Pass criterion (measurable) | Evidence location |
|---|---|---|---|
| H1 sweep (E15) | `e15-route-sweep.yaml` | every route in the table is requested as anonymous + 3 roles; findings listed; **zero unauthenticated 2xx outside the documented allowlist**, or each exception listed with its source line; sweep runs in < 15 min | evidence/P06/ |
| H1 gate | `make shield` (mock with a broken route) | exit code ≠ 0 and the output names the broken route; the unbroken mock exits 0 | tests |
| H2/H5 IPMI (E16) | `e16-ipmi-default-key.yaml` | default image: constant detected + port 623 open; after `PATCH IPMI.ProtocolEnabled=false`: port closed; hardened image: no `phosphor-ipmi-net`, port closed. No RAKP traffic sent (captured: none) | evidence/P06/ |
| H3 (E17a) | `e17-first-login.yaml` | default image: root `PasswordChangeRequired false` (finding); hardened: true, every URI except the password change returns 403, after the change normal access works | evidence/P06/ |
| H4/H5 posture (E17) | `e17-posture.yaml` | score default vs hardened printed per item with source; hardened score > default score by a stated margin; every checklist item has a public source | evidence/P06/ |
| H6 bad image (E18) | `e18-bad-image.yaml` | on hardened: all 5 forms refused with a reason, BMC healthy after each (Redfish 200, services active, no restart); on default: result recorded as-is (if signatures are not checked, that is the finding) | evidence/P06/ |
| H6 fuzz | `make fuzz-run` | 3 targets × 30 min, exec counts and crash counts logged; any crash is triaged (private note), none claimed fixed without a re-run | evidence/P06/fuzz/ |
| H7 CVE watch | `make cve-watch` twice | first run lists findings for the SBOM; second run emits 0 new events; adapter output has package, CVE, severity | evidence/P06/ |
| Carried SSE | restart-loop script | 10 of 10 restarts deliver a leak event, or the failure is reproduced and explained | evidence/P06/ |
| Regression | P01–P05 stories on the default image | all pass | evidence/P06-regression/ |
| Wire | `make verify P=06` | tshark/decoder agree, no empty capture | evidence/P06/ |
| Honesty | contract tests + UI | labels "our checklist, not a certification", "no exploit", "emulated", signature-check finding stated as measured | tests |
| Cost | COST-LEDGER | within §11 | ledger |

## 8. Demo story for this phase
`stories/shield-before-after.yaml` (`--step`): (1) the default BMC is probed: every web page is requested as stranger / read-only / operator / admin and the surprises are listed; (2) the IPMI door is open and carries a known weak constant; (3) the root password has never been changed; (4) the posture score is shown with each item; (5) the same checks on the hardened BMC: IPMI closed, first login forces a new password, score rises; (6) a damaged firmware package is refused five ways; (7) the CVE watch lists new advisories for the image's parts; (8) the ledger verifies. Each check also exists as its own story (E15–E18).

## 9. Documentation outputs
Block READMEs (7) with `tests/`; ADRs 0023 (two image variants), 0024 (prober: static map + live sweep, safe-methods rule), 0025 (no own CVE fix: detect + mitigate), 0026 (fuzz scope and where crash details live), 0027 (CVE feed choice); BASELINE.md; glossary (auth boundary, privilege, posture score, fuzzing, SBOM, CVE watch); reuse register, clean-room (CISA/NSA sheet, NIST, gitleaks rules, cvelistV5), upstream-status rows (observations only, nothing posted); devlog; manager log entry; REPORT.md with the plain-words summary first.

## 10. Risks and timeboxes
| Risk | Likelihood | Fallback | Timebox |
|---|---|---|---|
| Route parser misses overrides or features/* routes | medium | hand-listed overrides with source lines; sweep also works from live `GET` discovery as a cross-check; list gaps | 1 day |
| Prober changes BMC state or locks accounts | medium | safe-method allowlist; empty-body writes to non-allowlisted routes; fresh boot per run; test users only | design |
| Signature check is really ON in the default image | low–medium | the finding changes to "verified"; bad-image still proves refusal on both | task 2 |
| Hardened image breaks the bench (forced password change, no IPMI) | medium | bench never needed IPMI; `shield/first-login` updates credentials for that run; default image stays the regression image | task 9 |
| Fuzzers find a crash in code we depend on | medium | triage privately (`docs/private/`), no details in tracked docs, report only per question 1; never claim a fix we did not test | – |
| cvelistV5 download is large / slow | low | depth-1 clone or the zip (609 MB); deleted after the run; if too big, run the watch against a smaller package subset | 2 h |
| Homebrew LLVM install is big | low | skip fuzzing runs, keep harnesses + unit evidence, ask | task 5 |
| Mac load disturbs timing-sensitive stories | medium | fuzz runs one at a time with the Mac otherwise idle; no story runs during fuzzing | – |
| Scope (7 capabilities + 2 carried) too big | medium | order Mac-first; cut list agreed by name with Nurul at task 9 (candidates: oversized-image form, third fuzz target) | review at task 9 |

## 11. Effort and cloud cost estimate (announced before anything runs)
- Work: Part A ≈ 4–5 days (Mac), Part B ≈ 3–4 days.
- VM: one session to build `hardened` and export the rootfs/SBOM (first rebuild of changed recipes ≈ 20–40 min; the kernel does not change), then 2–4 short rebuilds. **Expected 1.5–3 VM hours ≈ $0.3–0.6; hard cap 6 h ≈ $1.2.**
- Mac disk: Homebrew LLVM ≈ 1–2 GB; cvelistV5 zip ≈ 0.6 GB (≈ 3 GB unpacked, deleted after); second image 64 MiB; free space today 21 GiB.

## 12. Questions for Nurul
1. **Reporting rules changed (2026-09-11):** OpenBMC now takes security reports as GitHub *draft advisories* and says issues "discovered with AI-assistance" must **not** go through that process (fixes go through normal Gerrit). Our pldmd crash and SPDM findings were found with AI help. How do you want to handle the planned pldmd report (D-010), and should I stop treating the repo-private gate as "until the report is sent" and re-plan it with you? (Nothing is sent by me either way.)
2. OK with **two image variants** (`default` stays the regression/bench image; `hardened` is new) and before/after in every Shield story?
3. **CVE-2026-16141:** no patch of our own (maintainer is on it, repo move pending); we detect it and mitigate by configuration (IPMI off), and keep watching Gerrit. OK?
4. OK to **install Homebrew LLVM** (≈ 1–2 GB) for fuzzing?
5. OK to **download the CVE list** (`cvelistV5`, ≈ 0.6 GB zip, ≈ 3 GB unpacked, deleted after each run) for the CVE watch?
6. Fuzz budget: 3 targets × 30 minutes, one at a time with the Mac idle. OK, or shorter/longer?
7. CVE watch output: trace events plus a daily diff file only (proposed), or also ledger entries (needs a new Coordinator method)?
8. The posture score is **our checklist mapped to the CISA/NSA "Harden BMCs" sheet and OpenBMC's own security docs**, labelled "not a certification". OK, since no CIS/OCP/DMTF BMC standard exists?
9. Prober scope: safe methods only on a fresh boot with test users; no write-style probing of real configuration. OK?

**Answers (Nurul, 2026-10-21): "Accept all nine proposals in section 12 as written."** Note for question 1: the proposal was to re-plan the reporting gate with Nurul; no report is sent by me, and the repo stays private until that is settled.
