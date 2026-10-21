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
