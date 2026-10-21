# Block · observe/redfish-events
Status: prototype (depends on two unposted local bmcweb patches) · Features: S7, C4 · Since: P05

## In plain words
Checks that the BMC announced a specific event on its live event stream, not only wrote it into a log, and how soon after the cause it did so. Like listening for the building's loudspeaker after you pull the alarm.

## What happens inside (step by step)
1. At boot the bench opened the stream `GET /redfish/v1/EventService/SSE`.
2. A BMC component writes a journal entry carrying a registered Redfish message id; rsyslog copies it to `/var/log/redfish`; bmcweb watches that file and pushes the event.
3. The block finds the event by message id and measures time since an earlier event (the anchor).
```mermaid
sequenceDiagram
  participant S as Coordinator / leakdetector
  participant J as journal
  participant R as rsyslog
  participant W as bmcweb
  participant C as Console / bench
  S->>J: REDFISH_MESSAGE_ID=Environmental.1.1.LeakDetectedCritical
  J->>R: imjournal
  R->>W: /var/log/redfish
  W->>C: SSE event
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| message_id | string | LeakDetectedCritical | text the event's MessageId must contain |
| anchor | string | "" | title text of an earlier trace event; latency is measured from it |
| within_s | integer | 5 | latency limit when an anchor is given (0 = no limit) |
| wait_s | integer | 15 | how long to wait |
| min_count | integer | 1 | how many events |

## Requires / provides
Requires `bmc.running`. Provides `events.read`.

## Engineering detail
ADR 0021: bmcweb only forwards messages whose id is compiled into its registries (Environmental 1.1.0, ResourceEvent 1.3.0 ...). With `redfish-dbus-log` on (needed for CPER LogEntry resources) stock bmcweb does not start the file watcher; patch `0005-event-watcher-with-dbus-log.patch` starts it too. The CPER LogEntry itself is not an SSE event on this chain; the Coordinator's verdict about it is (`ResourceStatusChanged*`).

## Reused vs new code
Reuse: bmcweb event service, rsyslog imjournal, the pattern of vendor layers for the `/var/log/redfish` rule. New: rule file, one-hunk bmcweb patch, Coordinator journal events.

## How it is verified
`blocks/observe/redfish-events/tests`; stories E04, E05 (verdict event), E12 (leak event within 5 s), E13 (PumpFailed).

## Known limits
Emulated, not real hardware. Events with ids that bmcweb does not know are silently dropped by bmcweb.

## History
LOG.md entry about `redfish-dbus-log` and the file watcher.
