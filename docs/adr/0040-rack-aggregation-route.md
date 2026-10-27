# ADR 0040 · Rack view through bmcweb's own Redfish aggregation
Date: 2026-10-27 · Phase: P08 · Status: accepted (prototype; awaiting Nurul's acceptance of the phase)

## Context
A rack has several BMCs. We want one BMC to list the others' chassis, systems and managers (A1).

## Options considered
1. Write an aggregator of our own (new code, new attack surface, a second Redfish tree to keep right).
2. Use bmcweb's built-in Redfish aggregation (meson option `redfish-aggregation`, REST route `AggregationService/AggregationSources`): reuse; sources are kept in memory only.
3. A separate rack manager outside the BMCs (out of scope for this phase).

## Decision
Option 2. The image builds bmcweb with `-Dredfish-aggregation=enabled`. The bench registers satellites through the REST route and gives the main BMC the satellite's self-signed certificate in `/etc/ssl/certs/authority/<subject-hash>.<n>` and a host alias (`testhost`), because the aggregator verifies certificate and name.

## Consequences
- Found by running it: forwarding a single resource crashed bmcweb on the pinned version (a use-after-free of a `url_view` in `RedfishAggregator::aggregateAndHandle`). One local patch (`patches/bmcweb/0007`, applied through the bbappend) fixes it; nothing was posted upstream (D-014: after the project, via the security list if it qualifies).
- A frozen satellite does not stop the main BMC's own answers (2.4 s measured) but the merged `/Managers` list takes about 37-45 s to give up on it; the story asserts that measured behaviour, not a 10 s one (DEVIATIONS row 3).
- Registrations vanish when bmcweb restarts; the bench registers again.
- The aggregator drops the fragment of embedded links (`#/Oem/OpenBmc`): the only difference found between a forwarded and a direct answer; compared away and documented.

## Evidence and links
Story E24, `docs/phases/P08-scale-and-power/LOG.md` (findings 1-4), blocks `scale/satellite`, `scale/rack-view`.
