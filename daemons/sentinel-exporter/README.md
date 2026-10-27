# sentinel-exporter (prototype, F5)

**What it is, in one line:** a tiny web page on the BMC (loopback only) that publishes the Coordinator's facts in the OpenMetrics text format, so a standard monitoring system can read them.

**Status:** PROTOTYPE. Listens on 127.0.0.1:9101 only; no D-Bus client of its own. Metrics are model power and estimated energy in the emulator ("emulated, not real hardware").

## What it publishes
21 metric families (E40 shows them), among them open holds, ledger length, facility power and energy (joules), power cap state and the count of peer takeovers. The output is accepted by the reference parser `prometheus_client.parser` (checked in the unit tests and by the block `observe/metrics-check`, which also compares holds and ledger length with the BMC's own values: 1 = 1 and 15 = 15 in E40).

## Files
`src/metrics.{hpp,cpp}` (rendering) · `src/main.cpp` · `systemd/` · `test/` (6 tests).
Block: `observe/metrics-check`; carbon line: `observe/carbon-report` (E x grid intensity, table in `docs/data/grid-intensity.json`). Story: E40. Decisions: [ADR 0042](../../docs/adr/0042-metrics-exporter.md), [ADR 0044](../../docs/adr/0044-carbon-estimate.md).
