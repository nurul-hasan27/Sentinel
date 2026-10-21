# P05 · LOG (append as you go; newest at the bottom)

## 2026-10-21 · T1+T3 tests/ for every block, BMC timestamps
Type: decision
What happened: every block now has `tests/`; the contract test requires it (211 tests pass). Trace events carry `source_time_us` (BMC clock) and the console shows it.
Exact error / evidence: pytest "import file mismatch" for same-basename test files; fixed with unique module names.
Time lost: ~20 min. Worth showing in "What it took"? no

## 2026-10-21 · T2 patch fit
Type: discovery
What happened: bmcweb 94207 ps8 + 94266 ps6 and dbus-sensors 83809 ps5 + 92317 ps2 apply cleanly on our pins. Stored as patches. 94207 has symlink-mode files, so the recipe must use `PATCHTOOL = "git"`. See PATCH-FIT.md.
Worth showing in "What it took"? no

## 2026-10-21 · T4 GPIO spike passed on attempt 1
Type: discovery
What happened: `qom-set gpioV4 true/false` on `/machine/soc/gpio` (QMP, from the Mac) gave `RISING EDGE offset: 172` / `FALLING EDGE offset: 172` in `gpiomon gpiochip0 172` on the running p04-fixed image. gpiochip0 has 208 lines; line = 8 x letter index + bit.
Decision: ADR 0019. Fallback (GPIO_SIM) not needed.
Time lost: 0.
Worth showing in "What it took"? yes (the host can make the BMC see a pin change)

## 2026-10-21 · T5 latency harness and first data
Type: discovery
What happened: `bench/latency-experiment.py` sends N reports over lane A on a freshly booted image and times each acknowledgement. First conditions (1,000 reports each): baseline 2 late (over 0.95 s), probes off 2, probes off + Coordinator stopped 6, probes off + spdmd stopped 3. Median ack time with probes on 0.157 s, off 0.103 s. Late acks are rare, not tied to the Coordinator or spdmd, and each late one is a 3 s stall (three 1.0 s timeouts). Full table in LATENCY.md when the matrix ends.
Worth showing in "What it took"? yes (measure before fixing)

## 2026-10-21 · SSE: redfish-dbus-log silently disables the /var/log/redfish watcher
Type: discovery (plan gap)
What happened: reading bmcweb's `event_service_manager.hpp` on the VM: `if constexpr (BMCWEB_REDFISH_DBUS_LOG) { dbus monitor only if the experimental flag } else { filesystem watcher }`. Our image has redfish-dbus-log on since P03, so no watcher for `/var/log/redfish` is ever started; the plan assumed the rsyslog route alone would deliver events. The experimental D-Bus watcher uses the entry's Message as the id, which is not a registry id for phosphor events, so it cannot be used either.
Decision: one-hunk local patch `patches/bmcweb/0005-event-watcher-with-dbus-log.patch` (start the file watcher in both cases), ADR 0021. Inside the plan's risk row ("local bmcweb patch if registry reasons"), recorded here and in the report; not a new feature.
Time lost: ~25 min reading source. Worth showing in "What it took"? yes

## 2026-10-21 · Parse error: rsyslog redfish.conf not found
Exact error: `Unable to get checksum for rsyslog SRC_URI entry redfish.conf: file could not be found`
Cause: the file was written into the sentinel-facility files directory instead of recipes-extended/rsyslog/files. Fix: moved. Time lost: 4 min.

## 2026-10-21 · Live debugging of E12 (five findings, ~1.2 h)
Type: discovery
1. `request_power_off` failed: `org.freedesktop.systemd1.NoSuchUnit: Unit phosphor-wait-power-off@0.service not found`. The state manager receives the request (journal line "Change to Chassis Requested Power State: Off") but the evb image has no power-off unit. Decision: record the step as "request delivered, nothing switched" with the raw error (ADR 0020), never as a power-off.
2. The leak detector's own phosphor event carries no `REDFISH_MESSAGE_ID` in the journal on this image, so nothing was written to /var/log/redfish for it. Decision: the Coordinator announces the registered `Environmental.1.1.LeakDetected*` / `PumpFailed` id itself, first, before the slower steps.
3. bmcweb on this pin compiles in only Base, Heartbeat, OpenBMC, ResourceEvent, TaskEvent, Telemetry (`GET /redfish/v1/Registries`). `Environmental.1.1.*` was silently dropped. The plan said it was already registered: wrong. Decision: one-line patch `0006-register-environmental-registry.patch` (include the header that already ships in the tree). Also my own typo: the id format is `Registry.Major.Minor.Key`, so `ResourceEvent.1.3.0.…` is invalid; fixed to `ResourceEvent.1.3.…`.
4. Reaction time 14 s instead of 1 s when the leak was injected right after Redfish came up: the emulated BMC is still starting services. Decision: `facility/leak` waits until the detector is on D-Bus and 30 s have passed since Redfish was ready (`settle_s`); with that the SSE event arrives within the 5 s check.
5. The carried Redfish LeakDetection route maps any active detector to Critical (it has no level). E12b therefore expects Critical on the Redfish page and says why; the grade comes from the Coordinator.
Also: the SSE probe cut event text at 300 chars, hiding the MessageId of longer messages (raised to 900).
Time lost: ~70 min, 3 image rebuilds (23 min, then 3 x ~3 min). Worth showing in "What it took"? yes

## 2026-10-21 · Flagship story built (bad-night-in-the-rack) - three findings
Type: discovery
1. First attempt: the very first report after boot timed out twice at 1.0 s and failed over to lane B before any cable was cut (the carried ack-latency problem hitting a failover story). Fix: failover stories set `ack_timeout_s: 4.0, retries: 1` explicitly (LATENCY.md); the bench warns when the host is busy.
2. A new device plugged into a lane whose old endpoint mctpd still knows was never discovered (120 s timeout). Fix: new block `fault/unplug-accelerator` and a BMC restart before the forged part is attached.
3. After a BMC restart the bench's event-stream subscription was dead (bmcweb restarted); the bench now re-subscribes. In one flagship run the leak events still did not arrive on the re-subscribed stream although they were in /var/log/redfish and the journal; a manual reboot-then-leak test delivered them. NOT reproduced, cause unknown (the stream was re-opened right after Redfish came up, while the BMC was still starting). The flagship therefore puts the leak before the restart. Open observation for the report.
Worth showing in "What it took"? yes

## 2026-10-21 · Review findings and decisions
Type: decision
- three-lane-failover passed 4 of 6 runs (r2: I²C gave no answer after the switch; r5: mctpd could not set up the I²C endpoint). Not an ack-latency effect (4 s timeouts, quiet host). The 3/3 criterion of PLAN section 7 is therefore NOT met for that story; reported in VERIFY/REPORT/BACKLOG and put to Nurul as a decision.
- Flagship Act 5 first deferred the activation because of the old memory-error hold, not the leak. Fixed: the story now releases that hold first; the deferral is by `leak-blocks-firmware` (ledger entry 20). The plan's "activation allowed before the leak" and "release then allow" steps are not in the flagship (E12/E14 show them).
- Power-off step reads "request delivered" (the ledger ok means the state manager received it). `observe/redfish-events` relabelled prototype. VERIFY lists the other review points (image size, SSE timing scope, E01 once, untraced handler hop).
Time lost: ~25 min. Worth showing in "What it took"? yes (independent review caught an overclaim)

## 2026-10-21 · I²C lane fixed (three-lane-failover 4/6 -> 6/6)
Type: error + fix
Exact errors: r2 `active_lane == 'i2c'` got 'usb' (no acknowledgement on i2c for 8 s); r5 `SetupEndpoint mctpi2c9 -> Call failed: Request failed`.
Cause: (1) the accelerator block waited for discovery on the first lane only; the first report after the switch hit an I²C lane pldmd was still discovering. (2) the first SetupEndpoint after the mctpd restart can fail once.
Fix: per-lane PLDM request record in the emulator, block waits for PDR requests on every attached lane; bring_up_lanes retries SetupEndpoint 3x (4 s apart). No image change. Tests +2.
Result: 6/6 three-lane-failover; six other multi-lane stories re-run, all pass. Time: ~50 min (investigation 15, fix 10, runs 25). Worth showing in "What it took"? yes
