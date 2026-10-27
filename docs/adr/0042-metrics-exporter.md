# ADR 0042 · Metrics exporter (OpenMetrics) that only reads
Date: 2026-10-27 · Phase: P08 · Status: accepted (prototype)

## Context
Operators want the BMC's decisions, holds, ledger size, witness state, facility readings, power and energy in a format monitoring tools read (F5).

## Options considered
1. Expose through Redfish telemetry (bmcweb telemetry service): large, and our numbers are not Redfish sensors.
2. A new small service `sentinel-exporter` that reads the ledger file and asks the cooling unit and power model, and serves OpenMetrics text.
3. Add a metrics endpoint to the Coordinator (puts network code into the safety daemon).

## Decision
Option 2. No D-Bus, no write access (`ReadOnlyPaths`), loopback by default (`127.0.0.1:9101`). A LAN bind is a setting; if used it is a network door the exposure check must list. The page is verified with the reference parser (`prometheus_client`, bench only); `promtool` and Prometheus were not run.

## Consequences
The ledger is read as written and not verified by the exporter: a number is a report, not proof. Counters carry `_total`; units follow the metric name.

## Evidence and links
Story E40, block `observe/metrics-check`, `daemons/sentinel-exporter/test`.
