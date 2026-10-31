# Backlog: things deferred on purpose (each has an owner phase)

Rule: when a phase plan is written, it must pick up every item whose "Owner phase" matches.

## Image wishlist (needs a rebuild on the cloud VM; batch them into ONE build to save credit)
| Item | Why | Owner phase | Notes |
|---|---|---|---|
| ~~bmcweb SSE route~~ DONE 2026-10-20 | Verified live on the stock image: SSE needs `Accept: text/event-stream`; probe + block built (evidence/P02/sse-live.txt). No rebuild needed | closed | – |
| ~~I²C MCTP controller node, USB nodes~~ DONE (P02): I²C controller on i2c9 added by patch; USB needed no DTS change | – | closed | – |
| ~~UART1/UART2, pldm, pldmtool, mctpd in the image~~ DONE (P02) | – | closed | via meta-sentinel |
| rsyslog writing `/var/log/redfish` (so bmcweb turns log lines into events) | stock image emits no organic events | P02/P03 | Only if SSE alone is not enough |
| Sensors and inventory (entity-manager config, dbus-sensors) so Redfish `Chassis` is not empty | `observe/sensor-read` currently reads only BMC health metrics | P05 (facility) or earlier if a story needs it | Emulated sensors via QEMU/gpio-sim, labelled as emulated |
| `meta-sentinel` layer wired into the build | holds the bbappends above | P02 | Currently an empty placeholder |

| ~~mctpd CAP_NET_RAW drop-in~~ DONE (image since rebuild #2). Still to do: report the packaging gap upstream | mctpd needs it for SetupEndpoint | Nurul / P02 close | |
| ~~Serial unit ordering; no default I2C unit~~ DONE (rebuild #2/#3) | – | closed | |
| ~~Fix~~ pldmd SEGV fixed in our image (patches/pldm). Still: report it (zero-length GetPDR response; pldm 71b1b2b675, OpenBMC master of 2026-10-19) through OpenBMC's security process | device-triggered crash | **before the repo goes public** (Nurul) | do not publish details; reproducer = Terminus(pdr_mode="empty") |

## Demo-system gaps (no rebuild needed)
| Item | Owner phase |
|---|---|
| ~~Story step `wait_until`~~ DONE (P02) | closed |
| ~~Web console "Next step" button~~ DONE (P02). Live run end to end in the TUI: still open | P03 |
| `run --speed` (pace live runs) | P09 (presenter polish) |
| ~~Wire probe + tshark cross-check~~ DONE (P02) | closed |
| Console screens: bug-vs-fix, break-it, what-it-took, impact, data contract, presenter | P04 / P09 as in PHASES.md |
| Clean git tree stamp in env.json (commit before evidence runs) | every phase |

## Added during P02
| Item | Owner phase |
|---|---|
| Make the bench's lane bring-up part of the image (units that call `sentinel-mctp-lane` for serial/I2C/USB) so the BMC side needs no SSH | P03/P04 (only if a story needs hands-free boot) |
| Commit before evidence runs (env.json says dirty tree) | every phase |
| Report mctpd packaging gap (CAP_NET_RAW) upstream | Nurul after Gerrit/CLA check |
| Propose `mctp-i2c-bridge` and `usb-mctp` QEMU devices to the OpenBMC QEMU fork authors | later, optional |
| TUI live run end to end (`sentinel tui stories/e05-fatal-drain.yaml`) in an interactive terminal | P04 |
| Playwright test of the console ledger view; "verify" button in the console | P04 |
| Add dbus/journal/SSE events to the trace for the processor → log entry hop (normalizer mappings) | P04 |
| ~~Coordinator rebuilds open holds from the ledger on restart~~ DONE in source (P03 follow-up; goes into the next image) | – |
| ~~Key file created with mode 0600 from the start~~ DONE in source (next image) | – |
| ~~Re-run P01/P02 stories on the P03 image~~ DONE: all 10 pass (evidence/P03-regression); E03 needed a 2 s timeout, see LOG | – |
| ~~Block contract + honesty-label test for every block~~ DONE (test_block_contract.py). Per-block unit tests: new blocks only (enforcement-check) | P04 for the older blocks |
| Record the p03b image manifest/BitBake log in evidence/P03 | next VM session |

## MUST be finished in P04 (carried out of P03 with Nurul's agreement, 2026-10-20 — not optional)
| Item | Done when |
|---|---|
| TUI live run end to end (`sentinel tui <story>`), incl. step mode | a recorded TUI run of E05 and the flagship, with a test that drives the TUI headlessly |
| Console ledger screen: "Verify" button, tamper highlight test, Playwright test on recorded fixtures | Playwright passes on E05 (intact) and E27/E27c (tampered) fixtures |
| Trace events for the processor → log-entry hop and for Coordinator D-Bus calls | DONE in P04 (Redfish SSE push events: **P05**, with rsyslog `/var/log/redfish` rule + event source) |
| Lane bring-up inside the image (no SSH from the bench) — decision Q6 revisited | image brings lanes up by itself or ADR says why not |
| (P04 finished: TUI live run, Verify button + Playwright, trace hops, lane start-up in image — all DONE, see VERIFY) |
| Firmware-activation enforcement (hold blocks the update service); host reboot/power-cycle enforcement is DONE (ADR 0014) | P07 (needs the updater); the Coordinator already answers `firmware.activate` |
| Hardware-backed signing key (TPM) | P06 attestation phase; software key stays labelled until then |

## Added by P04 amendment 1 (2026-10-21)
| Item | Phase |
|---|---|
| Redfish push events (SSE) for new log entries and Coordinator verdicts: rsyslog rule feeding `/var/log/redfish`, journal messages with `REDFISH_MESSAGE_ID`, registered message ids | P05 (with leak events) |
| spdmd-level PQC (change 95216 + 93245, 92689, 85916 + libspdm 4.0 bump) | when those changes merge, or P09 if time remains |
| Show the BMC's own timestamps in the evidence view (probes batch differently) | P05 |

## Added by P04 (2026-10-21)
| Items left from the P04 review: ledger `failed_step` field and a `deny-until-trusted` rule (P07); tests/ for the older P03/P02 blocks (P05); pqc check should read the post-negotiation algorithm; re-appraise a device swapped on the same EID (P07) | – |
| Item | Phase |
|---|---|
| Reference values / CoRIM signature checked on the BMC (today on the laptop) and secure provisioning of anchors per device | P07 (with post-update attestation) |
| spdmd-level ML-DSA once 95216 and its parents merge; ComponentIntegrity association so the Redfish page fills | when merged upstream |
| Ack-latency spikes (2 % of reports over 1 s in emulation): make failover stories insensitive (longer ack timeout by default) or find the source | P05 |
| Hot-plug re-discovery after a cable cut (today bench-driven for I²C/USB; serial starts by itself) | P05/P08 |
| `Release(who)` records a name given by a root caller, not an authenticated identity | P07 |

## Added during P05
| Item | Owner phase |
|---|---|
| ~~I²C lane intermittent (three-lane-failover 4/6)~~ FIXED in P05 (discovery wait on every lane, SetupEndpoint retry): 6/6. Hot-plug re-discovery after a cable cut remains | P08 |
| After a BMC restart, events written to /var/log/redfish were once not delivered on the re-opened stream (not reproduced by hand) | P06 (investigate) |
| Offer the one-line bmcweb Environmental-registry include and the watcher fix upstream (needs Nurul's go) | after the pldmd report is sent |
| Leak/valve/pump poll is ours; adopt a real CDU/valve interface when dbus-sensors 82574 merges | later |
| E01 default timeout (1.0 s) still shows ~5 unconfirmed reports per 1,000 on a quiet host; consider 2 s default | P06 |

## Added during P06
| Item | Owner phase |
|---|---|
| I²C failover reliability (three-lane-failover 9 of 13 since the first bench fix): in failing runs pldmd never sends a PLDM request on the I²C endpoint; the bench restarts mctpd, pldmd keeps stale endpoints. Candidates: do not restart mctpd for I²C/USB; give pldmd the endpoint through mctpd's own discovery; test with `busctl monitor` on mctpd/pldmd during bring-up | P08 |
| Update manager abort after some accepted packages (private note docs/private/software-manager-finding.md): triage with ASan/valgrind, then decide the route under D-014 | after the manager has been asked |
| Offer upstream: code-mgmt enforce a failed signature without field mode (or make the advisory behaviour visible); Redfish NetworkProtocol IPMI toggle; bmcweb watcher + registry patches (P05) | after the pldmd route of D-014 is settled |
| Account lockout is off by default (AccountLockoutThreshold 0): hardened variant could set it; mDNS (avahi) is the one undocumented open door | P07/P08 hardening round |
| Triage the 123 advisories (37 at CVSS 7+): which packages are really reachable, which are backported | P09 |
| Hardened image smoke runs of the older stories (they open SSH at boot): add a `first-login` option to bmc-boot | P07 |

## Added during P07
| Item | Owner phase |
|---|---|
| A signed release list the update gate checks (package hash + version) before the first byte is sent: packages carry no signature at our pin | P09 or a hardening round |
| BMC image A/B update and rollback (needs a real second flash bank or a board with one in QEMU) and the Coordinator gate on `phosphor-software-manager` activations | P09 / hardware |
| Per-device SPDM re-negotiation after a device restart (today `spdmd` is restarted and every SPDM device is re-attested) | with the spdm authors |
| The host state manager is slower to publish than the stories assume (E05c start-up race): give every story step that needs it an explicit "ready" wait | P08 |
| Offer the QEMU Aspeed GPIO observation (data write ignored while the pin is an input) and the pldm observations (package format, component object, cancel request) once the manager has been asked | after D-014 |
| Share test results of the carried staged-update patch with its author (Gerrit 93800) | after D-014 |
| A Redfish `UpdateService` route that uses the same gate (stretch not done) | P09 |
| The 24-72 h soak should include repeated update/rollback cycles | P09 |
| Scrub raw pldmd lines about the failure-path oddity from tracked evidence before the repo is ever made public; decide whether the untracked P06 evidence folders (~360 MB) go into git | before any publication |
| Production exit criteria 1-6 (signed release list; reset-path prevention; authenticated hold release; off-box ledger checkpoints + key protection; BMC firmware recovery; hardware validation): see docs/phases/P07-lifecycle/EXIT-CRITERIA.md. First emulator follow-up proposed: lifecycle stories on the hardened image (first-login step) | after Nurul's go on a follow-up plan |

| P09-F1 ledger rotation (needs approval): Coordinator keeps the whole evidence ledger in RAM (1.4 kB/entry, +154 % start size over 120 boots). Proposed fix: memory-bound ledger, file format unchanged; real file rotation stays a later option. See docs/phases/P09-closure-polish-soak/AMENDMENT-1-ledger-rotation.md | P09 amendment, after Nurul approves |
