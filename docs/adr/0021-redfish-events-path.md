# ADR 0021 · Push events (SSE) come from journal entries with registered message ids, through /var/log/redfish
Date: 2026-10-21 · Phase: P05 · Status: accepted (prototype label)

## Context
Carried item: Redfish push events. bmcweb's stock path tails `/var/log/redfish` (format `<time> <Registry.Major.Minor.Key>,<args>`) and only forwards ids compiled into its registries. The D-Bus path is marked experimental and non-functional.
## Discovery (found while building, not in the approved plan)
With `redfish-dbus-log` on (needed since P03 for CPER LogEntry resources), bmcweb starts no file watcher at all, so nothing reaches SSE subscribers except test events. The experimental D-Bus watcher drops entries whose Message is not a registry id.
## Second and third discovery (live debugging)
- bmcweb's `registries_selector.hpp` includes only Base, Heartbeat, OpenBMC, ResourceEvent, TaskEvent and Telemetry. `Environmental.1.1.*` was dropped silently. One-line patch `0006-register-environmental-registry.patch`.
- The leak detector's own phosphor event has no `REDFISH_MESSAGE_ID` in the journal on this image. The Coordinator therefore announces `Environmental.1.1.LeakDetected{Critical,Warning,Normal}` and `PumpFailed` itself (first, before the slower steps).
- Message ids are `Registry.Major.Minor.Key` (four parts): `ResourceEvent.1.3.ResourceStatusChangedCritical`, not `1.3.0`.

## Options considered
1. Turn `redfish-dbus-log` off: loses the CPER LogEntry resources (P03 feature). No.
2. Enable the experimental D-Bus subscription flag: entries carry phosphor event names, not registry ids; dropped. No.
3. One-hunk local bmcweb patch (`patches/bmcweb/0005-event-watcher-with-dbus-log.patch`): start the file watcher in both cases. (chosen; Upstream-Status Pending)
## Decision
Option 3, plus: rsyslog `imjournal` and a rule writing journal entries that carry `REDFISH_MESSAGE_ID` to `/var/log/redfish`; leak and pump events use the registered `Environmental.1.1.LeakDetected*` and `PumpFailed` (announced by the Coordinator); the Coordinator's verdicts use `ResourceEvent.1.3.ResourceStatusChanged{Critical,Warning,OK}` (resource name and status as arguments). The CPER LogEntry itself is not an SSE event on this chain; the Coordinator's verdict about it is.
## Consequences
Prototype label. If upstream makes the file watcher independent of `redfish-dbus-log`, the patch drops out. Ids bmcweb does not know are silently dropped, so every new event id must exist in a bmcweb registry. Nothing was posted upstream.
## Evidence and links
docs/phases/P05-facility/LOG.md, blocks/observe/redfish-events, stories E04/E05/E12/E13.
