# Where open BMC stacks lag, and what I built

**Everything here ran on an emulated BMC (OpenBMC `evb-ast2600` in QEMU) with emulated accelerators and a software TPM. Nothing ran on real hardware. Every number points at a saved file; `python3 bench/check-report-links.py docs/reports/FINAL-REPORT.md` checks that the files exist.** Public specs, public code and public advisories only; nothing here says anything about any vendor's closed BMC.

## In plain words
OpenBMC is the open-source firmware that runs a server's management controller. It does the basics well. This project tested what happens around it when something goes wrong: a coolant leak, a device that lies about its firmware, a bad update, a power surge, a rack of many BMCs. Where a feature was missing, I reused public code first, and built a small prototype only where nothing existed. Every feature is a "block" you can drop into a story and run live, step by step, in a terminal or the web console, and every run is saved so it can be replayed.

## What exists (and how far it is proven)
| Area | What the prototype does | Proof (saved runs and reports) | State |
|---|---|---|---|
| Error reporting | device errors become standard Redfish log entries | `docs/phases/P03-error-intelligence/REPORT.md` | prototype |
| Attestation | the BMC checks a device's identity and firmware against signed values and quarantines a bad one | `docs/phases/P04-trust/REPORT.md` | prototype |
| Facility (cooling, leaks) | a leak closes a valve and opens a hold that only two people can release | `docs/phases/P05-facility/REPORT.md`, `evidence/P09/final/e32b-hold-release-redfish-run1` | prototype |
| Hardening | forced first password change, no IPMI over LAN, signed images, a route sweep | `docs/phases/P06-shield/REPORT.md` | prototype |
| Safe updates | gate, spare bank, re-attest, health window, automatic rollback, BMC's own update | `docs/phases/P07a-closure-and-bmc-update/REPORT.md` | prototype |
| Rack scale | one BMC lists others, a partner takes over with the hold still open, surge capping, metrics, carbon estimate | `docs/phases/P08-scale-and-power/REPORT.md` | prototype |
| Closure (this phase) | update survives a BMC reboot (F4), ledger key sealed in a TPM, hold release by two logged-in users, power on D-Bus, lane re-discovery, rack restart, standby-first update | `docs/phases/P09-closure-polish-soak/REPORT-A.md`, `evidence/P09/final/` | prototype |

## What this phase measured
- **Regression on the final images:** 81 regression bundles pass (73 on s17, 8 on s17-hardened; e10u not counted) and all 39 Stage A and flagship bundles pass; `e10u` is the one story that must fail on a fixed image. Bundles in `evidence/P09-regression/final/`, log in `evidence/P09/run-log.txt`.
- **Wire cross-check (our decoder against tshark):** 99,623 packets from 55 captures agree, 0 disagree (`evidence/P09-regression/final/`). For `evidence/P09/` 9,136 of 9,138 agree; the 2 are empty USB captures in the two failed stall-hunt bundles in `evidence/P09/stall-bundles/`, which is what an empty capture is reported as.
- **Tests:** `make test` 646 passed, 2 skipped; C++ under address and undefined-behaviour sanitizers 156 passed; `make shield` 7 passed; console tests 27 passed (the live test needs the default image) (`docs/phases/P09-closure-polish-soak/VERIFY.md`; the raw logs were not saved as files).
- **Flagship stories (3 runs each, all pass):** `stories/bad-night-in-the-rack.yaml`, `stories/flagship-update-under-fire.yaml`, `stories/flagship-rack-day.yaml`; bundles in `evidence/P09/final/`.
- **Soak (planned 24 h, ran 21.93 h):** 120 update, rollback and quarantine cycles, all 120 pass, 0 service restarts, 0 out-of-memory lines (`evidence/P09/soak/summary.json`). **The memory-growth check failed**, against a limit set before the run: the Coordinator's start size grew 1,949 → 4,957 kB over 120 boots because it holds the whole evidence ledger in memory and the ledger is never rotated (cause read from the code, not yet proven from ledger counts); spdmd and the logging service also grew across boots (cause not investigated); the recorder's own failing number is journald +145.95 % and rsyslog +53.8 % inside the 5.1 h idle boot (first 10 % of samples against the last 10 %), mixed with the recorder's own SSH logins. The limit was not changed afterwards.
- **Footprint:** the six Sentinel packages are 837,590 bytes of package files against a 30,175,232-byte compressed root file system, about 2.8 % (a rough share of two compressed sizes, not a measured difference to a stock image) (`evidence/P09/footprint/footprint.json`). Idle RAM after the soak: 850,276 kB available of 1,008,412 kB, Coordinator 4,978 kB. Hardened-image RAM and CPU were not measured.
- **Known public bugs in the image (CVE triage):** 175 findings by Bootlin `sbom-cve-check`; of the 71 rows with CVSS 7 or more (70 distinct CVEs; one is listed for two packages), 41 affected (by version; reachability not tested), 12 fixed, 17 not affected with a stated reason, 2 under investigation after review (`evidence/P09/vex/summary.json`, statements in `evidence/P09/vex/sentinel-s17.openvex.json`, method in `docs/adr/0051-vex-triage-method.md`). `lrzsz` is installed and has two serious open advisories; it is not needed and should leave the image.

## Where the open stack lags (gaps, each tied to a public fact)
These are open-source gaps only; see `docs/upstream-status.md` for the Gerrit changes, what is carried as a patch and what has not been posted.
1. No safe-update orchestration across BMC, host and device: the update, the health window and the rollback have no common owner. Prototype: `blocks/lifecycle/`.
2. Device attestation exists in pieces (SPDM requester, ComponentIntegrity) but nothing turns a verdict into an action such as a hold. Prototype: the Coordinator in `daemons/sentinel-coordinator/`.
3. Leak and cooling events have no standard safety path with a two-person release. Prototype: `blocks/facility/`, `stories/e32b-hold-release-redfish.yaml`.
4. A BMC pair has no tested failover that keeps a safety hold; ours is a prototype, not the upstream design. `stories/e39b-standby-first-update.yaml`.
5. Default credentials in network IPMI (RAKP): no fix found upstream when checked; the hardened image turns it off. `docs/upstream-status.md`.

## What is not shown
- Any real hardware result (the validation kit in Stage C is a plan, not a result).
- The I²C lane stall: cause not found after 3 attempts (`docs/phases/P09-closure-polish-soak/DEVIATIONS.md` item 7).
- A fix for the soak's growth finding (needs a design change: ledger checkpoint or rotation).
- E40b energy comparison, promtool in the checks, E41 time-to-traffic check (DEVIATIONS 13-15).
- E24b and E39b on the hardened image.
- A security report to OpenBMC: that waits until the project is shown to the manager (D-014).
